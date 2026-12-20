using UnrealBuildTool;
public class DestroyAll : ModuleRules
{
    public DestroyAll(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] {"Core","CoreUObject","Engine","InputCore","MeshDescription","StaticMeshDescription"});
    }
}
