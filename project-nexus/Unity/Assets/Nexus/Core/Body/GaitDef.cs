namespace Nexus
{
    /// <summary>How the steps of a body look. The clips are shared by a skeleton family, these numbers shape them.</summary>
    public sealed class GaitDef
    {
        /// <summary>Set of clips: "" for the common ones, otherwise the ending of the clip names, for example "_heavy".</summary>
        public string Set = "";
    }
}
