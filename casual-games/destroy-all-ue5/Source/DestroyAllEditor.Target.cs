using UnrealBuildTool;
public class DestroyAllEditorTarget : TargetRules
{
    public DestroyAllEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        ExtraModuleNames.Add("DestroyAll");
    }
}
