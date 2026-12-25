#ifndef NEXUS_LIGHT_INCLUDED
#define NEXUS_LIGHT_INCLUDED

// Light without a direction. The open air has six colours, one per axis, and every room, cave or hall close to the camera is a box with colours of its own
// (see Ambience.cs and Data/light.json). It is asked per pixel, so a room seen through a door is right from both sides.
#define NX_ROOMS 8
float4 _NxAir[6];                               // +x -x +y -y +z -z, w of the first: brightness of the sides
float4 _NxRoomAt[NX_ROOMS];                     // centre, w width of the soft edge in metres
float4 _NxRoomSize[NX_ROOMS];                   // half size, w 1 = dome: round walls up to the centre, a half ellipsoid above
float4 _NxRoomTurn[NX_ROOMS];                   // cosine and sine of the yaw, z strength, w how much sun may enter
float4 _NxRoomUp[NX_ROOMS];                     // on floors, w brightness of the sides
float4 _NxRoomSide[NX_ROOMS];                   // on walls, w share of the open air that is added
float4 _NxRoomDown[NX_ROOMS];                   // on ceilings, w how much darker it gets toward the ceiling
float4 _NxRooms;                                // x count, y light that lamps throw back from their surroundings, z brightness where the reflections were taken, w least light in corners
float4 _NxFigure;                               // rgb light from the camera on people and machines, w edge light

struct NxAmbient { float3 light; float sun, mirror; };

NxAmbient NxAmbientAt(float3 p, float3 n)
{
    NxAmbient o; float3 q = n*n;
    float3 open = q.x*(n.x > 0 ? _NxAir[0].rgb : _NxAir[1].rgb)+q.y*(n.y > 0 ? _NxAir[2].rgb : _NxAir[3].rgb)+q.z*(n.z > 0 ? _NxAir[4].rgb : _NxAir[5].rgb);
    float level = _NxAir[0].w; o.light = open; o.sun = 1; int count = min((int)_NxRooms.x, NX_ROOMS);
    [loop] for (int k = 0; k < count; k++)
    {
        float4 at = _NxRoomAt[k], size = _NxRoomSize[k], turn = _NxRoomTurn[k]; float3 d = p-at.xyz;
        float3 a = float3(turn.x*d.x-turn.y*d.z, d.y, turn.y*d.x+turn.x*d.z), e = abs(a)-size.xyz;
        float outside = size.w > .5 ? (a.y > 0 ? (length(a/size.xyz)-1)*min(size.x, size.y) : max(length(a.xz)-size.x, e.y)) : max(e.x, max(e.y, e.z)), w = saturate(.5-outside/at.w); if (w <= 0) continue;
        w = w*w*(3-2*w)*turn.z; float2 m = float2(turn.x*n.x-turn.y*n.z, turn.y*n.x+turn.x*n.z); float4 up = _NxRoomUp[k], side = _NxRoomSide[k], down = _NxRoomDown[k];
        // The two pairs of walls differ a little. Without that a corner is one flat colour.
        float3 c = q.y*(n.y > 0 ? up.rgb : down.rgb)+side.rgb*(m.x*m.x*1.15+m.y*m.y*.87); c *= 1-down.w*saturate(a.y/size.y*.5+.5);
        o.light = lerp(o.light, c+open*side.w, w); o.sun = lerp(o.sun, turn.w, w); level = lerp(level, up.w, w);
    }
    o.mirror = clamp(level/max(_NxRooms.z, 1e-3), .08, 4); return o;
}

// Corners never go black: light that bounces between bright walls fills them, dark walls keep a small rest.
float3 NxCorner(float a, float3 albedo)
{
    a = lerp(_NxRooms.w, 1, a); float3 x = 2.0404*albedo-.3324, y = -4.7951*albedo+.6417, z = 2.7552*albedo+.6903; return max(a, ((a*x+y)*a+z)*a);
}

float4 _NxRimWarm, _NxRimCool;                  // edge light on the side of the sun and on the other one, black = the picture of 0.3.1
// Fill and edge light that keep a figure apart from what is behind it. It scales with the light of the place, so nobody glows.
float3 NxFigureFill(float3 n, float3 v) { return _NxFigure.rgb*(.35+.65*saturate(dot(n, v))); }
// Far away a thin edge falls between the pixels, so it gets wider there.
float3 NxFigureRim(float3 n, float3 v, float3 p) { float r = pow(1-saturate(dot(n, v)), lerp(3, 1.5, saturate((distance(p, _WorldSpaceCameraPos)-4)/20))); float field = _NxAnomaly.w > .01 ? saturate((_NxAnomaly.w-distance(p, _NxAnomaly.xyz))/4) : 0; float3 old = _NxFigure.rgb*(_NxFigure.w*r*saturate(.55+.45*n.y))+float3(.34, .62, .78)*(field*r*.55); if (dot(_NxRimWarm.rgb, 1) < 1e-4) return old;
    // The drawn edge: a clear line close by, a wider one far off. Warm where the light stands, violet on the other side.
    float away = saturate((distance(p, _WorldSpaceCameraPos)-3)/22), f = 1-saturate(dot(n, v)), line_ = smoothstep(lerp(.62, .34, away), lerp(.94, .80, away), f), side = dot(n, _MainLightPosition.xyz);
    return old*.7+(_NxRimWarm.rgb*saturate(side*1.1+.15)+_NxRimCool.rgb*saturate(.55-side*.9))*line_*saturate(.62+.38*n.y); }
#endif
