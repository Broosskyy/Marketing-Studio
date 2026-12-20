// Planar street reflections and a mip-filtered highlight pass.
const beauty=new T.WebGLRenderTarget(1,1,{minFilter:T.LinearMipMapLinearFilter,generateMipmaps:true})
beauty.texture.generateMipmaps=true
const post=new T.Scene(),lens=new T.OrthographicCamera(-1,1,1,-1,0,1)
const grading=new T.ShaderMaterial({
 uniforms:{beauty:{value:beauty.texture}},
 vertexShader:'varying vec2 p;void main(){p=uv;gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:`varying vec2 p;uniform sampler2D beauty;
 void main(){
 vec3 c=texture2D(beauty,p).rgb;
 vec3 local=textureLod(beauty,p,2.).rgb;
 vec3 bloom=textureLod(beauty,p,4.).rgb;
 vec3 air=textureLod(beauty,p,6.).rgb;
 c=max(vec3(.0),c+(c-local)*.12);
 c+=max(vec3(0.),local-.36)*.55+bloom*bloom*.8+air*air*.68;
 c=1.-exp(-c*1.35);
 c=pow(c,vec3(1.11,1.08,1.05));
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
 street.visible=false;sky.visible=false
 layers[0].forEach(m=>m.visible=false)
 scene.scale.y=-1
 R.shadowMap.autoUpdate=false
 R.setRenderTarget(reflected);R.render(scene,camera)
 scene.scale.y=1
 street.visible=sky.visible=true
 layers[0].forEach(m=>m.visible=true)
 R.shadowMap.autoUpdate=true
 }
 R.setRenderTarget(beauty);R.render(scene,camera)
 R.setRenderTarget(null);R.render(post,lens)
}
