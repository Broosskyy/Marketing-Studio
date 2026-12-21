using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.Controls;

namespace Kranich
{
    public sealed class Controls
    {
        public Vector2 Move,Look,Click;
        public float Zoom;
        public bool Touch,Tap,Accept,Prev,Next,Pause,Bag,Fire,Aim,Use,Pick,Drop,Repair,Pulse,
            Equip,Sprint,Jump,Dodge,Slide,Lock,Side,Shoulder,Stats;
        public float Width,Height,Scale;
        int walk=-1,view=-1;
        public Vector2 Pad;
        public static readonly string[] Labels={"Feuer","E","Sprung","Q","G","1","2","Ziel","Lauf","Sack","II","Rolle","F"};
        public Rect Button(int i)
        {
            float x=Width,y=Height;
            switch(i) {
                case 0:return new Rect(x-145,y-156,128,104);
                case 1:return new Rect(x-260,y-142,100,90);
                case 2:return new Rect(x-151,y-242,134,70);
                case 3:return new Rect(x-249,y-233,78,72);
                case 4:return new Rect(x-349,y-137,73,76);
                case 5:return new Rect(24,y-350,70,69);
                case 6:return new Rect(106,y-350,70,69);
                case 7:return new Rect(x-146,y-324,128,64);
                case 8:return new Rect(189,y-350,81,69);
                case 9:return new Rect(x-104,211,91,60);
                case 10:return new Rect(x-192,211,72,60);
                case 11:return new Rect(x-368,y-233,103,71);
                default:return new Rect(x-244,y-324,77,64);
            }
        }
        static bool Down(ButtonControl b)=>b!=null && b.wasPressedThisFrame;
        static bool Held(ButtonControl b)=>b!=null && b.isPressed;
        Vector2 ScreenPoint(Vector2 p)=>new Vector2(p.x,Screen.height-p.y)/Scale;
        public void Read(bool play,float dt)
        {
            Scale=Mathf.Min(Screen.width/1110f,Screen.height/720f);
            Width=Screen.width/Scale; Height=Screen.height/Scale;
            var k=Keyboard.current; var m=Mouse.current; var g=Gamepad.current;
            var t=Touchscreen.current;
            if (t!=null && t.primaryTouch.press.isPressed) Touch=true;
            else if(Down(m?.leftButton)||Down(k?.anyKey)||Down(g?.buttonSouth)) Touch=false;
            Move=g?.leftStick.ReadValue()??Vector2.zero;
            if(k!=null) Move+=new Vector2(k.dKey.ReadValue()-k.aKey.ReadValue(),k.wKey.ReadValue()-k.sKey.ReadValue());
            Look=(g?.rightStick.ReadValue()??Vector2.zero)*(175*dt);
            Zoom=0;
            if(!Touch && m!=null) {
                if(play) Look+=m.delta.ReadValue()*.133f;
                Zoom=-Mathf.Sign(m.scroll.y.ReadValue())*(m.scroll.y.ReadValue()==0?0:.57f);
                Click=ScreenPoint(m.position.ReadValue());
            }
            Tap=!Touch && Down(m?.leftButton);
            Accept=Down(k?.enterKey)||Down(g?.buttonSouth);
            Prev=Down(k?.upArrowKey)||Down(g?.dpad.up);
            Next=Down(k?.downArrowKey)||Down(g?.dpad.down);
            Pause=Down(k?.escapeKey)||Down(g?.startButton);
            Bag=Down(k?.tabKey)||Down(g?.selectButton);
            Aim=(!Touch && Held(m?.rightButton))||Held(g?.leftTrigger);
            Fire=(!Touch && Held(m?.leftButton))||Held(g?.rightTrigger);
            Sprint=Held(k?.leftShiftKey)||Held(g?.leftStickButton);
            Jump=Down(k?.spaceKey)||Down(g?.buttonSouth);
            Use=Held(k?.eKey)||Held(g?.buttonWest);
            Pick=Down(k?.eKey)||Down(g?.buttonWest);
            Drop=Down(k?.gKey)||Down(g?.dpad.right);
            Repair=Down(k?.digit2Key)||Down(g?.dpad.left);
            Pulse=Down(k?.digit1Key)||Down(g?.leftShoulder);
            Equip=Down(k?.qKey)||Down(g?.buttonNorth);
            Lock=Down(k?.fKey)||Down(g?.rightStickButton);
            Side=Down(k?.cKey)||Down(g?.dpad.down);
            Shoulder=Down(k?.vKey)||Down(g?.dpad.up);
            Slide=Down(k?.leftCtrlKey)||Down(g?.rightShoulder);
            Dodge=Down(k?.leftAltKey)||Down(g?.buttonEast);
            Stats=Down(k?.f3Key);
            if(!play && Down(g?.buttonEast)) Pause=true;
            Pad=Vector2.zero;
            if(Touch && t!=null) foreach(var f in t.touches) {
                int id=f.touchId.ReadValue();
                if(!f.press.isPressed) {
                    if(id==walk) walk=-1;
                    if(id==view) view=-1;
                    continue;
                }
                bool start=f.press.wasPressedThisFrame;
                var p=ScreenPoint(f.position.ReadValue());
                if(!play) {
                    if(start) { Tap=true; Click=p; }
                    walk=view=-1;
                    continue;
                }
                if(start && p.x<290 && p.y>Height-268) walk=id;
                if(id==walk) {
                    Pad=Vector2.ClampMagnitude((p-new Vector2(139,Height-141))/88,1);
                    Move=new Vector2(Pad.x,-Pad.y);
                    Sprint|=Pad.magnitude>.97f;
                    continue;
                }
                if(id==view) { Look+=f.delta.ReadValue()*(.17f/Scale); continue; }
                int key=0;
                while(key<Labels.Length && !Button(key).Contains(p)) key++;
                switch(key) {
                    case 0: Fire=true; Look+=f.delta.ReadValue()*(.17f/Scale); break;
                    case 1: Use=true; Pick|=start; break;
                    case 2: Jump|=start; break;
                    case 3: Equip|=start; break;
                    case 4: Drop|=start; break;
                    case 5: Pulse|=start; break;
                    case 6: Repair|=start; break;
                    case 7: Aim=true; break;
                    case 8: Sprint=true; break;
                    case 9: Bag|=start; break;
                    case 10: Pause|=start; break;
                    case 11: Dodge|=start; break;
                    case 12: Lock|=start; break;
                    default: if(start) view=id; break;
                }
            }
            Move=Vector2.ClampMagnitude(Move,1);
        }
    }
}
