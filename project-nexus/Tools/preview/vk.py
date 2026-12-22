"""Runs compiled Nexus shader passes on a Vulkan device (a software one is enough) and returns the picture as an array.

Small on purpose: SPIR-V reflection for names and offsets, one colour and one depth target, any number of draws.
Clip space, depth direction and texture origin follow D3D, like the shaders expect.
"""
import ctypes
import struct
import numpy as np
import vulkan as vk

FLOAT4 = vk.VK_FORMAT_R32G32B32A32_SFLOAT


class Stage:
    """One compiled stage: the binary and where its uniforms, textures and samplers live."""

    def __init__(self, code, set_index):
        w = np.frombuffer(code, np.uint32).copy()
        names, members, deco, mdeco, types, consts, variables = {}, {}, {}, {}, {}, {}, []
        i = 5
        while i < len(w):
            op, n = w[i] & 0xffff, w[i] >> 16
            a = w[i+1:i+n]
            if op == 5:
                names[a[0]] = a[1:].tobytes().split(b'\0')[0].decode()
            elif op == 6:
                members.setdefault(a[0], {})[int(a[1])] = a[2:].tobytes().split(b'\0')[0].decode()
            elif op == 71:
                if a[1] == 34:
                    w[i+3] = set_index
                deco.setdefault(a[0], {})[int(a[1])] = int(a[2]) if len(a) > 2 else 1
            elif op == 72:
                mdeco.setdefault((a[0], int(a[1])), {})[int(a[2])] = int(a[3]) if len(a) > 3 else 1
            elif op in (19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 32):
                types[a[0]] = (int(op), [int(x) for x in a[1:]])
            elif op == 43:
                consts[a[1]] = int(a[2])
            elif op == 59:
                variables.append((a[0], a[1], int(a[2])))
            i += n
        self.code, self.set = w.tobytes(), set_index
        self.buffers, self.textures, self.samplers, self.inputs, self.storage = {}, {}, {}, {}, {}

        def size(t, d):
            op, a = types[t]
            if op in (21, 22):
                return 4
            if op == 23:
                return a[1]*4
            if op == 24:
                return 64 if a[1] == 4 else a[1]*16
            if op == 28:
                return consts[a[1]]*deco.get(t, {}).get(6, 16)
            if op == 30:
                return max(mdeco[(t, k)][35]+size(m, d+1) for k, m in enumerate(a))
            return 16

        for tp, vid, storage in variables:
            base = types[tp][1][1]
            op, a = types[base]
            d, name = deco.get(vid, {}), names.get(vid, '')
            if storage == 2 and op == 30:   # uniform buffer or structured buffer
                if name.startswith('type.StructuredBuffer') or deco.get(base, {}).get(3):
                    self.storage[name] = d[33]
                    continue
                m = {members[base][k]: (mdeco[(base, k)][35], size(t, 0)) for k, t in enumerate(a)}
                self.buffers[name] = (d[33], (size(base, 0)+15)//16*16, m)
            elif storage == 12:
                self.storage[name] = d[33]
            elif storage == 0 and op == 25:
                self.textures[name] = (d[33], a[1], a[3])   # binding, dim (1 = 2D, 3 = cube), arrayed
            elif storage == 0 and op == 26:
                self.samplers[name] = d[33]
            elif storage == 1 and 30 in d:
                self.inputs[name.replace('in.var.', '')] = d[30]


class Device:
    def __init__(self):
        app = vk.VkApplicationInfo(pApplicationName='nexus-preview', applicationVersion=1, pEngineName='none', engineVersion=1, apiVersion=vk.VK_MAKE_VERSION(1, 1, 0))
        self.inst = vk.vkCreateInstance(vk.VkInstanceCreateInfo(pApplicationInfo=app), None)
        self.gpu = vk.vkEnumeratePhysicalDevices(self.inst)[0]
        for g in vk.vkEnumeratePhysicalDevices(self.inst):
            if 'llvmpipe' in vk.vkGetPhysicalDeviceProperties(g).deviceName:
                self.gpu = g
        self.name = vk.vkGetPhysicalDeviceProperties(self.gpu).deviceName
        q = vk.VkDeviceQueueCreateInfo(queueFamilyIndex=0, queueCount=1, pQueuePriorities=[1.0])
        have = vk.vkGetPhysicalDeviceFeatures(self.gpu)
        self.dev = vk.vkCreateDevice(self.gpu, vk.VkDeviceCreateInfo(pQueueCreateInfos=[q], pEnabledFeatures=have), None)
        self.queue = vk.vkGetDeviceQueue(self.dev, 0, 0)
        self.pool = vk.vkCreateCommandPool(self.dev, vk.VkCommandPoolCreateInfo(flags=2, queueFamilyIndex=0), None)
        self.mem = vk.vkGetPhysicalDeviceMemoryProperties(self.gpu)
        self.cache, self.white = {}, None

    # ---- memory
    def _alloc(self, req, flags):
        for i in range(self.mem.memoryTypeCount):
            if req.memoryTypeBits >> i & 1 and self.mem.memoryTypes[i].propertyFlags & flags == flags:
                return vk.vkAllocateMemory(self.dev, vk.VkMemoryAllocateInfo(allocationSize=req.size, memoryTypeIndex=i), None)
        raise RuntimeError('no memory type')

    def buffer(self, data, usage):
        data = data if isinstance(data, bytes) else np.ascontiguousarray(data).tobytes()
        n = max(len(data), 16)
        b = vk.vkCreateBuffer(self.dev, vk.VkBufferCreateInfo(size=n, usage=usage), None)
        m = self._alloc(vk.vkGetBufferMemoryRequirements(self.dev, b), 6)
        vk.vkBindBufferMemory(self.dev, b, m, 0)
        p = vk.vkMapMemory(self.dev, m, 0, n, 0)
        p[:len(data)] = data
        vk.vkUnmapMemory(self.dev, m)
        return b, m

    def run(self, record):
        c = vk.vkAllocateCommandBuffers(self.dev, vk.VkCommandBufferAllocateInfo(commandPool=self.pool, level=0, commandBufferCount=1))[0]
        vk.vkBeginCommandBuffer(c, vk.VkCommandBufferBeginInfo(flags=1))
        record(c)
        vk.vkEndCommandBuffer(c)
        vk.vkQueueSubmit(self.queue, 1, vk.VkSubmitInfo(pCommandBuffers=[c]), None)
        vk.vkQueueWaitIdle(self.queue)
        vk.vkFreeCommandBuffers(self.dev, self.pool, 1, [c])

    def image(self, w, h, fmt, usage, mips=1, layers=1, cube=False, aspect=1):
        im = vk.vkCreateImage(self.dev, vk.VkImageCreateInfo(flags=16 if cube else 0, imageType=1, format=fmt, extent=vk.VkExtent3D(w, h, 1), mipLevels=mips, arrayLayers=layers, samples=1, tiling=0, usage=usage), None)
        vk.vkBindImageMemory(self.dev, im, self._alloc(vk.vkGetImageMemoryRequirements(self.dev, im), 0), 0)
        view = vk.vkCreateImageView(self.dev, vk.VkImageViewCreateInfo(image=im, viewType=3 if cube else 1, format=fmt, subresourceRange=vk.VkImageSubresourceRange(aspect, 0, mips, 0, layers)), None)
        return im, view

    @staticmethod
    def _bar(c, im, old, new, mips=1, layers=1, aspect=1):
        b = vk.VkImageMemoryBarrier(srcAccessMask=0x1ffff, dstAccessMask=0x1ffff, oldLayout=old, newLayout=new, srcQueueFamilyIndex=0xffffffff, dstQueueFamilyIndex=0xffffffff, image=im, subresourceRange=vk.VkImageSubresourceRange(aspect, 0, mips, 0, layers))
        vk.vkCmdPipelineBarrier(c, 0x10000, 0x10000, 0, 0, None, 0, None, 1, b)

    def texture(self, levels, cube=False):
        """levels: list of mips, each an array (h, w, 4) or (6, h, w, 4) of float32."""
        levels = [np.asarray(a, np.float32) for a in levels]
        layers = 6 if cube else 1
        h, w = levels[0].shape[-3:-1]
        im, view = self.image(w, h, FLOAT4, 6, len(levels), layers, cube)
        b, m = self.buffer(b''.join(a.tobytes() for a in levels), 1)

        def rec(c):
            self._bar(c, im, 0, 7, len(levels), layers)
            at, regions = 0, []
            for k, a in enumerate(levels):
                hh, ww = a.shape[-3:-1]
                regions.append(vk.VkBufferImageCopy(bufferOffset=at, imageSubresource=vk.VkImageSubresourceLayers(1, k, 0, layers), imageExtent=vk.VkExtent3D(ww, hh, 1)))
                at += a.nbytes
            vk.vkCmdCopyBufferToImage(c, b, im, 7, len(regions), regions)
            self._bar(c, im, 7, 5, len(levels), layers)
        self.run(rec)
        vk.vkDestroyBuffer(self.dev, b, None)
        vk.vkFreeMemory(self.dev, m, None)
        return view

    # ---- drawing
    def draw(self, w, h, draws, clear=(0, 0, 0, 1)):
        """draws: dicts with vs, fs (Stage), attributes {semantic: array}, index, uniforms {name: array}, textures {name: view}, cull, blend, ztest, zwrite."""
        dev = self.dev
        col, colv = self.image(w, h, FLOAT4, 0x11)
        dep, depv = self.image(w, h, vk.VK_FORMAT_D32_SFLOAT, 0x24, aspect=2)
        at = [vk.VkAttachmentDescription(format=FLOAT4, samples=1, loadOp=1, storeOp=0, stencilLoadOp=2, stencilStoreOp=1, initialLayout=0, finalLayout=6),
              vk.VkAttachmentDescription(format=vk.VK_FORMAT_D32_SFLOAT, samples=1, loadOp=1, storeOp=0, stencilLoadOp=2, stencilStoreOp=1, initialLayout=0, finalLayout=6)]
        sub = vk.VkSubpassDescription(pipelineBindPoint=0, pColorAttachments=[vk.VkAttachmentReference(0, 2)], pDepthStencilAttachment=vk.VkAttachmentReference(1, 3))
        rp = vk.vkCreateRenderPass(dev, vk.VkRenderPassCreateInfo(pAttachments=at, pSubpasses=[sub]), None)
        fb = vk.vkCreateFramebuffer(dev, vk.VkFramebufferCreateInfo(renderPass=rp, pAttachments=[colv, depv], width=w, height=h, layers=1), None)
        ready = [self._prepare(d, rp, w, h) for d in draws]
        out, outm = self.buffer(bytes(w*h*16), 2)
        dout, doutm = self.buffer(bytes(w*h*4), 2)

        def rec(c):
            vk.vkCmdBeginRenderPass(c, vk.VkRenderPassBeginInfo(renderPass=rp, framebuffer=fb, renderArea=vk.VkRect2D(vk.VkOffset2D(0, 0), vk.VkExtent2D(w, h)),
                                    pClearValues=[vk.VkClearValue(color=vk.VkClearColorValue(float32=list(clear))), vk.VkClearValue(depthStencil=vk.VkClearDepthStencilValue(0, 0))]), 0)
            for pipe, layout, sets, vbs, ib, n in ready:
                vk.vkCmdBindPipeline(c, 0, pipe)
                vk.vkCmdBindDescriptorSets(c, 0, layout, 0, 2, sets, 0, None)
                vk.vkCmdBindVertexBuffers(c, 0, len(vbs), vbs, [0]*len(vbs))
                vk.vkCmdBindIndexBuffer(c, ib, 0, 1)
                vk.vkCmdDrawIndexed(c, n, 1, 0, 0, 0)
            vk.vkCmdEndRenderPass(c)
            vk.vkCmdCopyImageToBuffer(c, col, 6, out, 1, [vk.VkBufferImageCopy(imageSubresource=vk.VkImageSubresourceLayers(1, 0, 0, 1), imageExtent=vk.VkExtent3D(w, h, 1))])
            vk.vkCmdCopyImageToBuffer(c, dep, 6, dout, 1, [vk.VkBufferImageCopy(imageSubresource=vk.VkImageSubresourceLayers(2, 0, 0, 1), imageExtent=vk.VkExtent3D(w, h, 1))])
        self.run(rec)
        read = lambda m, n: np.frombuffer(bytes(vk.vkMapMemory(dev, m, 0, n, 0)[:n]), np.float32)
        return read(outm, w*h*16).reshape(h, w, 4), read(doutm, w*h*4).reshape(h, w)

    def _sampler(self, name):
        k = 'clamp' if 'lamp' in name else 'repeat'
        if 'oint' in name:
            k += 'p'
        if k not in self.cache:
            f, a = (0 if k.endswith('p') else 1), (2 if k.startswith('clamp') else 0)
            self.cache[k] = vk.vkCreateSampler(self.dev, vk.VkSamplerCreateInfo(magFilter=f, minFilter=f, mipmapMode=f, addressModeU=a, addressModeV=a, addressModeW=a, maxLod=16), None)
        return self.cache[k]

    def _prepare(self, d, rp, w, h):
        dev = self.dev
        if self.white is None:
            self.white = self.texture([np.ones((1, 1, 4))])
            self.dark = self.texture([np.zeros((6, 1, 1, 4))], True)
        layouts, sets, writes, keep = [], [], [], []
        sizes = [vk.VkDescriptorPoolSize(t, 64) for t in (0, 2, 6, 7)]
        pool = vk.vkCreateDescriptorPool(dev, vk.VkDescriptorPoolCreateInfo(maxSets=2, pPoolSizes=sizes), None)
        for st, bit in ((d['vs'], 1), (d['fs'], 16)):
            b = [(v[0], 6) for v in st.buffers.values()]+[(v[0], 2) for v in st.textures.values()]+[(v, 0) for v in st.samplers.values()]+[(v, 7) for v in st.storage.values()]
            layouts.append(vk.vkCreateDescriptorSetLayout(dev, vk.VkDescriptorSetLayoutCreateInfo(pBindings=[vk.VkDescriptorSetLayoutBinding(binding=x, descriptorType=t, descriptorCount=1, stageFlags=bit) for x, t in b]), None))
        sets = vk.vkAllocateDescriptorSets(dev, vk.VkDescriptorSetAllocateInfo(descriptorPool=pool, pSetLayouts=layouts))
        for st, s in ((d['vs'], sets[0]), (d['fs'], sets[1])):
            for name, (bind, size, mem) in st.buffers.items():
                raw = bytearray(size)
                for k, (off, n) in mem.items():
                    v = d['uniforms'].get(k)
                    if v is not None:
                        b = np.asarray(v).tobytes() if np.asarray(v).dtype in (np.int32, np.uint32) else np.asarray(v, np.float32).tobytes()
                        b = b[:n]
                        raw[off:off+len(b)] = b
                buf, _ = self.buffer(bytes(raw), 16)
                writes.append(vk.VkWriteDescriptorSet(dstSet=s, dstBinding=bind, descriptorCount=1, descriptorType=6, pBufferInfo=[vk.VkDescriptorBufferInfo(buf, 0, size)]))
            for name, (bind, dim, arr) in st.textures.items():
                view = d['textures'].get(name) or (self.dark if dim == 3 else self.white)
                writes.append(vk.VkWriteDescriptorSet(dstSet=s, dstBinding=bind, descriptorCount=1, descriptorType=2, pImageInfo=[vk.VkDescriptorImageInfo(None, view, 5)]))
            for name, bind in st.samplers.items():
                writes.append(vk.VkWriteDescriptorSet(dstSet=s, dstBinding=bind, descriptorCount=1, descriptorType=0, pImageInfo=[vk.VkDescriptorImageInfo(self._sampler(name), None, 0)]))
            for name, bind in st.storage.items():
                buf, _ = self.buffer(bytes(4096), 32)
                writes.append(vk.VkWriteDescriptorSet(dstSet=s, dstBinding=bind, descriptorCount=1, descriptorType=7, pBufferInfo=[vk.VkDescriptorBufferInfo(buf, 0, 4096)]))
        vk.vkUpdateDescriptorSets(dev, len(writes), writes, 0, None)
        layout = vk.vkCreatePipelineLayout(dev, vk.VkPipelineLayoutCreateInfo(pSetLayouts=layouts), None)
        entry = [vk.VkPipelineShaderStageCreateInfo(stage=bit, module=vk.vkCreateShaderModule(dev, vk.VkShaderModuleCreateInfo(codeSize=len(st.code), pCode=st.code), None), pName=st.entry) for st, bit in ((d['vs'], 1), (d['fs'], 16))]
        binds, attrs, vbs = [], [], []
        n = len(d['attributes']['POSITION'])
        for k, (sem, loc) in enumerate(d['vs'].inputs.items()):
            sem = {'POSITION0': 'POSITION', 'NORMAL0': 'NORMAL', 'TEXCOORD': 'TEXCOORD0'}.get(sem, sem)
            a = d['attributes'].get(sem)
            a = np.ones((n, 4), np.float32) if a is None else np.asarray(a, np.float32)
            if a.shape[1] < 4:
                a = np.concatenate([a, np.zeros((n, 3-a.shape[1]), np.float32), np.ones((n, 1), np.float32)], 1)
            vbs.append(self.buffer(a, 128)[0])
            binds.append(vk.VkVertexInputBindingDescription(k, 16, 0))
            attrs.append(vk.VkVertexInputAttributeDescription(location=loc, binding=k, format=FLOAT4, offset=0))
        blend = d.get('blend')
        state = vk.VkPipelineColorBlendAttachmentState(blendEnable=bool(blend), srcColorBlendFactor=(blend or (1, 0))[0], dstColorBlendFactor=(blend or (1, 0))[1], colorBlendOp=0, srcAlphaBlendFactor=1, dstAlphaBlendFactor=7 if blend else 0, alphaBlendOp=0, colorWriteMask=15)
        info = vk.VkGraphicsPipelineCreateInfo(pStages=entry,
            pVertexInputState=vk.VkPipelineVertexInputStateCreateInfo(pVertexBindingDescriptions=binds, pVertexAttributeDescriptions=attrs),
            pInputAssemblyState=vk.VkPipelineInputAssemblyStateCreateInfo(topology=3),
            pViewportState=vk.VkPipelineViewportStateCreateInfo(pViewports=[vk.VkViewport(0, h, w, -h, 0, 1)], pScissors=[vk.VkRect2D(vk.VkOffset2D(0, 0), vk.VkExtent2D(w, h))]),
            pRasterizationState=vk.VkPipelineRasterizationStateCreateInfo(polygonMode=0, cullMode=d.get('cull', 2), frontFace=1, lineWidth=1),
            pMultisampleState=vk.VkPipelineMultisampleStateCreateInfo(rasterizationSamples=1),
            pDepthStencilState=vk.VkPipelineDepthStencilStateCreateInfo(depthTestEnable=d.get('ztest', True), depthWriteEnable=d.get('zwrite', True), depthCompareOp=6),
            pColorBlendState=vk.VkPipelineColorBlendStateCreateInfo(pAttachments=[state]), layout=layout, renderPass=rp, subpass=0)
        pipe = vk.vkCreateGraphicsPipelines(dev, None, 1, info, None)[0]
        idx = np.asarray(d['index'], np.uint32)
        return pipe, layout, sets, vbs, self.buffer(idx, 64)[0], idx.size
