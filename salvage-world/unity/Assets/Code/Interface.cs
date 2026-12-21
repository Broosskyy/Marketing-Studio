using UnityEngine;
using System;
using static UnityEngine.Mathf;

namespace Kranich
{
    public sealed partial class Harbour
    {
        static readonly string[] profiles={"Low","Medium","High"};
        static readonly Color ink=new Color(.033f,.085f,.14f,.94f), amber=new Color(1,.73f,.25f),
            snow=new Color(1,.97f,.88f), red=new Color(1,.29f,.22f), faded=new Color(.67f,.8f,.83f);
        readonly string[] options=new string[5];
        int selected,count;
        float W=>pad.Width;
        float H=>pad.Height;
        Font book,title;
        GUIStyle style;
        void InitUI()
        {
            book=Resources.Load<Font>("barlow-Barlow-SemiBold");
            title=Resources.Load<Font>("barlowcondensed-BarlowCondensed-ExtraBoldItalic");
            pad.Read(false,0);
            pad.Touch=Application.isMobilePlatform;
        }
        void Options()
        {
            count=2;
            switch(page) {
                case Page.Title: options[0]="Expedition starten"; options[1]="Einstellungen"; break;
                case Page.Pause: options[0]="Weiter"; options[1]="Einstellungen"; options[2]="Rucksack"; count=3; break;
                case Page.Bag: options[0]="Zurück"; options[1]=run.Carrying?"Hände belegt":"Werkzeug wechseln"; break;
                case Page.Shop: options[0]="Zurück"; options[1]="Alles verkaufen   +"+run.Value; break;
                case Page.Settings:
                    count=4;
                    options[0]="Grafik     /     "+profiles[quality];
                    options[1]="Ton     /     "+(AudioListener.volume>0?"An":"Aus");
                    options[2]="Messwerte     /     "+(stats?"An":"Aus");
                    options[3]="Zurück";break;
            }
        }
        bool ListPage=>page==Page.Shop||page==Page.Bag;
        Rect Choice(int i)=>new Rect(77,ListPage?H-156+i*61:H-83-(count-1-i)*68,405,54);
        void MenuInput()
        {
            Options();
            if(pad.Pause || (page==Page.Bag && pad.Bag)) {
                if(page!=Page.Title) Open(page==Page.Settings?back:Page.Play);
                return;
            }
            if(pad.Next) selected=(selected+1)%count;
            if(pad.Prev) selected=(selected+count-1)%count;
            bool confirm=pad.Accept;
            for(int i=0;i<count;i++) if(pad.Tap && Choice(i).Contains(pad.Click)) {
                selected=i; confirm=true;
            }
            if(!confirm) return;
            if(page==Page.Settings) {
                if(selected==0) Quality((quality+1)%3);
                if(selected==1) AudioListener.volume=AudioListener.volume>0?0:1;
                if(selected==2) stats=!stats;
                if(selected==3) Open(back);
            } else if(selected==0) Open(Page.Play);
            else if(ListPage) {
                if(page==Page.Bag) run.Equip();
                else {Message("Verkauft   /   +"+run.Sell()); Open(Page.Play);}
            } else if(selected==2) Open(Page.Bag);
            else {back=page; Open(Page.Settings);}
        }
        void Fill(Rect r,Color c)
        {
            GUI.color=c;
            GUI.DrawTexture(r,Texture2D.whiteTexture);
            GUI.color=Color.white;
        }
        void Text(float x,float y,float w,float h,string s,int size,Color color,bool bold=false,bool center=false)
        {
            style.font=bold?title:book;
            style.fontSize=size;
            style.normal.textColor=color;
            style.alignment=center?TextAnchor.MiddleCenter:TextAnchor.MiddleLeft;
            GUI.Label(new Rect(x,y,w,h),s,style);
        }
        void Bar(float x,float y,float w,float h,float amount,Color c)
        {
            Fill(new Rect(x,y,w,h),new Color(.14f,.22f,.28f));
            Fill(new Rect(x,y,w*Clamp01(amount),h),c);
        }
        void OnGUI()
        {
            if(benchmark || Event.current.type!=EventType.Repaint || pad.Scale<=0) return;
            style??=new GUIStyle();
            var old=GUI.matrix;
            GUI.matrix=Matrix4x4.Scale(new Vector3(pad.Scale,pad.Scale,1));
            if(page==Page.Loading) {
                Fill(new Rect(0,0,W,H),ink);
                Text(0,H/2-94,W,88,"SALVAGE WORLD",76,snow,true,true);
                Bar(W/2-202,H/2+12,404,6,loading,mint);
                Text(0,H/2+28,W,45,"KRANICHBUCHT    /    "+RoundToInt(loading*100)+" %",20,mint,false,true);
            } else if(page==Page.Play) Hud();
            else Menu();
            GUI.matrix=old;
        }
        void Menu()
        {
            Options();
            Fill(new Rect(0,0,W,H),new Color(.03f,.06f,.13f,.23f));
            Fill(new Rect(32,0,498,H),ink);
            Fill(new Rect(77,42,38,5),amber);
            Text(77,52,420,39,"01     /     KRANICHBUCHT",21,mint);
            string caption=page==Page.Shop?"HANDEL":page==Page.Bag?"RUCKSACK":page==Page.Settings?"EINSTELLUNGEN":
                page==Page.Title?"SALVAGE WORLD":"PAUSE";
            Text(74,89,449,91,caption,page==Page.Title?71:60,snow,true);
            if(ListPage) {
                bool shop=page==Page.Shop;
                Text(78,180,405,33,shop?"Lager    /    "+run.Credits+" Credits":run.Pack.Count+
                    " von 12    /    "+(run.Blade?"Bergungshaken":"Karabiner"),23,amber);
                int y=224;
                for(int i=0;i<11;i++) {
                    int n=shop?run.Warehouse[i]:i==10&&run.Carrying?1:0;
                    if(!shop) foreach(int item in run.Pack) if(item==i) n++;
                    if(n==0) continue;
                    Text(78,y,295,29,n+"   "+Expedition.Names[i],20,snow);
                    Text(383,y,103,29,(Expedition.Prices[i]*n)+" Cr",20,mint);
                    y+=29;
                }
                if(y==224) Text(78,y,390,40,shop?"Noch keine Ware gesichert.":"Noch keine Funde.",22,faded);
            } else {
                Text(78,192,420,42,page==Page.Title?"Der Auftrag am Windrad":"Expedition "+(run.Runs+1),28,amber);
                Text(78,249,420,34,"Sammle Leuchtbehälter am Nordweg.",22,snow);
                Text(78,287,420,34,"Berge den Kern hinter den Wächtern.",22,snow);
                Text(78,325,420,34,"Sichere die Fracht im türkisen Ring.",22,snow);
                Text(78,370,422,34,"Bei Niederlage verlierst du den Rucksack.",19,faded);
            }
            for(int i=0;i<count;i++) {
                var r=Choice(i); bool current=i==selected;
                Fill(r,current?mint:new Color(.1f,.2f,.27f));
                Text(r.x+18,r.y,r.width-18,r.height,options[i],24,current?ink:snow);
            }
            Fill(new Rect(W-463,H-189,425,158),ink);
            Text(W-441,H-179,404,36,"FELDHANDBUCH",25,amber,true);
            if(pad.Touch) {
                Text(W-441,H-141,413,33,"Links laufen, rechts die Kamera drehen",19,snow);
                Text(W-441,H-109,413,33,"E aufnehmen   /   G ablegen   /   Q wechseln",18,snow);
                Text(W-441,H-77,413,33,"F Zielbindung   /   1 Impuls   /   2 Reparatur",18,faded);
            } else {
                Text(W-441,H-141,413,33,"WASD laufen    Shift sprinten    Leertaste springen",17,snow);
                Text(W-441,H-109,413,33,"E bergen    G ablegen    Q wechseln    Tab Rucksack",17,snow);
                Text(W-441,H-77,413,33,"F Zielbindung    1 Impuls    2 Reparatur    Esc Pause",17,faded);
            }
        }
        void Blip(Vector3 point,Color color,float radius)
        {
            Vector3 diff=point-pilot.Pos;
            var p=Vector2.ClampMagnitude(new Vector2(diff.x,-diff.z)*2.12f,69);
            Fill(new Rect(W-110+p.x-radius,107+p.y-radius,2*radius,2*radius),color);
        }
        void Hud()
        {
            if(hurt>0) Fill(new Rect(0,0,W,H),new Color(.9f,.1f,.08f,hurt*.57f));
            Fill(new Rect(25,24,319,126),ink);
            Fill(new Rect(25,24,5,126),mint);
            Text(44,29,235,37,"NELA    /    "+(run.Carrying?"KERN":run.Blade?"HAKEN":"KARABINER"),26,snow,true);
            Text(284,30,57,35,CeilToInt(run.Health).ToString(),23,mint);
            Bar(45,70,276,12,run.Health/100,mint);
            Bar(45,89,276,6,pilot.Stamina/100,amber);
            Text(45,103,287,38,"Sack   "+run.Pack.Count+"/12      "+run.Credits+" Cr     Lauf "+(run.Runs+1),20,snow);
            Fill(new Rect(W-198,19,176,176),ink);
            Fill(new Rect(W-187,105,154,3),new Color(.18f,.31f,.37f));
            Fill(new Rect(W-111,32,3,155),new Color(.18f,.31f,.37f));
            Text(W-130,17,40,22,"N",15,snow,false,true);
            foreach(var u in units) if(!u.Crate && Vector3.Distance(pilot.Pos,u.Body.position)<34) Blip(u.Body.position,red,4);
            foreach(var item in finds) if(Vector3.Distance(pilot.Pos,item.Key.position)<29) Blip(item.Key.position,faded,2);
            Blip(bay.Shop,Color.cyan,5); Blip(bay.Dock,mint,7);
            if(!run.Carrying) Blip(cargo.position,amber,6);
            Blip(pilot.Pos,snow,4);
            Blip(pilot.Pos+Quaternion.Euler(0,pilot.Yaw,0)*Vector3.forward*5,snow,2);
            bool returnNow=run.Carrying;
            var goal=returnNow?bay.Dock:cargo.position;
            Fill(new Rect(W/2-165,26,330,42),ink);
            Text(W/2-164,26,328,42,(returnNow?"Rückkehr":"Reaktorkern")+"    /    "+
                CeilToInt(Vector3.Distance(pilot.Pos,goal))+" m",21,returnNow?mint:amber,false,true);
            Text(W/2-24,H/2-24,48,48,focus?"[+]":"+",28,focus?amber:snow,false,true);
            if(prompt!="") {
                Fill(new Rect(W/2-187,H*.63f,374,48),ink);
                Text(W/2-187,H*.63f,374,48,prompt,22,snow,false,true);
                if(run.Progress>0) Bar(W/2-187,H*.63f+46,374,6,(float)(run.Progress/Expedition.Hold),mint);
            }
            if(msg>0) {
                Fill(new Rect(W/2-237,85,474,39),ink);
                Text(W/2-236,85,472,39,notice,19,mint,false,true);
            }
            if(pad.Touch) {
                Fill(new Rect(51,H-229,176,176),new Color(.04f,.09f,.14f,.5f));
                Fill(new Rect(106+pad.Pad.x*70,H-174+pad.Pad.y*70,66,66),mint);
                for(int i=0;i<Controls.Labels.Length;i++) {
                    var r=pad.Button(i);
                    Fill(r,i==1?mint:ink);
                    Text(r.x,r.y,r.width,r.height,Controls.Labels[i],23,i==1?ink:snow,false,true);
                }
            }
            Fill(new Rect(W/2-185,H-63,370,42),ink);
            Text(W/2-185,H-63,370,42,"1   Impuls "+Cool(run.Pulse)+"       2   Reparatur "+Cool(run.Repair),19,snow,false,true);
            if(stats) {
                Fill(new Rect(25,158,320,61),ink);
                Text(40,161,290,27,profiles[quality]+"    "+frameText,18,mint);
                Text(40,188,295,27,"Aufbau  "+readyMs+" ms    /    F3",18,faded);
            }
        }
        static string Cool(float s)=>s>0?CeilToInt(s)+" s":"bereit";
    }
}
