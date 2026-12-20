// Planar street reflections and a mip-filtered highlight pass.
const hdr=!mobile&&R.extensions.has('EXT_color_buffer_float')
const beauty=new T.WebGLRenderTarget(1,1,{type:hdr?T.HalfFloatType:T.UnsignedByteType,minFilter:T.LinearMipMapLinearFilter,generateMipmaps:true})
beauty.texture.generateMipmaps=true
const post=new T.Scene(),lens=new T.OrthographicCamera(-1,1,1,-1,0,1)
const grading=new T.ShaderMaterial({
 uniforms:{beauty:{value:beauty.texture},ripple:{value:new T.Vector4()},ratio:{value:1}},
 vertexShader:'varying vec2 p;void main(){p=uv;gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:`varying vec2 p;uniform sampler2D beauty;uniform vec4 ripple;uniform float ratio;
 void main(){
 vec2 delta=p-ripple.xy;
 float ring=length(delta*vec2(ratio,1.))-ripple.z;
 float distortion=(1.-smoothstep(.0,.053,abs(ring)))*ripple.w;
 vec2 coords=p-normalize(delta+.00001)*distortion;
 vec3 c=texture2D(beauty,coords).rgb;
 c+=vec3(.21,.56,.81)*distortion*4.;
 vec3 local=textureLod(beauty,p,2.).rgb;
 vec3 bloom=textureLod(beauty,p,4.).rgb;
 vec3 air=textureLod(beauty,p,6.).rgb;
 c=max(vec3(.0),c+(c-local)*.075);
 vec3 streaks=textureLod(beauty,p+vec2(.018,0.),3.).rgb+textureLod(beauty,p-vec2(.018,0.),3.).rgb;
 c+=max(vec3(0.),streaks-.59)*.085;
 c+=max(vec3(0.),local-.32)*.36+bloom*min(bloom,vec3(1.))*.72+air*air*.66;
 c=1.-exp(-c*1.31);
 c=pow(c,vec3(1.055,1.042,1.035));
 vec2 v=(p-.5);
 c*=1.08-.78*dot(v,v);
 gl_FragColor=vec4(c,1.);
 #include <colorspace_fragment>
 }`
})
post.add(new T.Mesh(new T.PlaneGeometry(2,2),grading))
const size=new T.Vector2()
let mirrorFrame=0
function photograph(){
 R.getDrawingBufferSize(size)
 beauty.setSize(size.x,size.y)
 asphalt.uniforms.pixelSize.value.copy(size)
 asphalt.uniforms.heroPos.value.set(S[0],S[1])
 if(!economy||mirrorFrame++%2===0){
 reflected.setSize(economy?256:512,economy?144:288)
 street.visible=false;sky.visible=false;rain.visible=false
 layers[0].forEach(m=>m.visible=false)
 scene.scale.y=-1
 R.shadowMap.autoUpdate=false
 R.setRenderTarget(reflected);R.render(scene,camera)
 scene.scale.y=1
 street.visible=sky.visible=true;rain.visible=rainEnabled
 layers[0].forEach(m=>m.visible=true)
 R.shadowMap.autoUpdate=true
 }
 R.setRenderTarget(beauty);R.render(scene,camera)
 R.setRenderTarget(null);R.render(post,lens)
}
