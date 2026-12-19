shader_type canvas_item;
uniform sampler2D grass:source_color,filter_linear,repeat_enable;
uniform sampler2D paths:filter_linear,repeat_disable;
uniform vec2 grid;
uniform vec3 tint;
uniform float snow;
uniform float still;
uniform float river;
varying vec2 xy;
void vertex(){
 xy=VERTEX;
}
void fragment(){
 vec2 uv=vec2(xy.x/112.0+xy.y/56.0,xy.y/56.0-xy.x/112.0);
 vec2 g=uv*0.079;
 vec3 a=texture(grass,g).rgb;
 vec3 b=texture(grass,g.yx*0.59).rgb;
 float luma=dot(a,vec3(0.35,0.55,0.1));
 float l2=dot(b,vec3(0.35,0.55,0.1));
 float v=luma*0.8+l2*0.2;
 vec2 z=(uv+(vec2(luma,l2)-0.36)*0.87)/grid;
 vec3 map=texture(paths,z).rgb;
 vec2 border=min(uv,grid-uv);
 float rim=min(border.x,border.y);
 float keep=smoothstep(-0.2,0.78,rim);
 vec3 meadow=(tint*(0.42+1.55*v)+0.19*a)* (0.92+0.13*sin(uv.x*0.55+uv.y*0.25));
 vec3 frost=vec3(0.70,0.79,0.82)+vec3(v-0.3)*0.7;
 meadow=mix(meadow,frost,snow);
 float level=smoothstep(0.04,0.76,map.r)*keep;
 vec3 trail=mix(vec3(0.75,0.592,0.38),vec3(0.65,0.56,0.45),map.g)*(0.72+v*0.94);
 trail=mix(trail,frost,snow*0.32);
 vec3 col=mix(meadow,trail,level);
 if (river>0.0){
  float d=abs(uv.y-river+(luma-0.33)*0.64);
  float tm=TIME*(1.0-still);
  float rip=sin(uv.y*31.0+sin(uv.x*1.8-tm)*2.0+luma*8.0+tm*3.0);
  vec3 water=mix(vec3(0.055,0.27,0.30),vec3(0.30,0.61,0.60),d*1.55+v-0.2);
  col=mix(col,vec3(0.13,0.20,0.15)+v*0.25,1.0-smoothstep(0.45,1.0,d));
  col=mix(col,water+0.08*rip+0.15*smoothstep(0.96,1.0,rip),1.0-smoothstep(0.44,0.64,d));
 }
 float haze=smoothstep(0.0,9.0,-rim);
 col=mix(col,vec3(0.08,0.18,0.19),haze*0.80);
 COLOR=vec4(col,1.0);
}
