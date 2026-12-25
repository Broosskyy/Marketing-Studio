namespace Nexus
{
    /// <summary>
    /// Things that are played but not finished. They carry a small quiet label where they first appear, and one switch in the settings takes all of them out.
    /// </summary>
    public static class Prototypes
    {
        const string Key = "nx_prototypes";
        static int on = -1;
        public static bool On
        {
            get { if (on < 0) on = Prefs.GetInt(Key, 1); return on > 0; }
            set { on = value ? 1 : 0; Prefs.SetInt(Key, on); }
        }
        /// <summary>The name with the label behind it.</summary>
        public static string Label(string name) => Loc.T(name)+"  <size=60%>"+Loc.T("Prototype")+"</size>";
        /// <summary>For a second line of its own.</summary>
        public static string Tag => Loc.T("Prototype");
    }
}
