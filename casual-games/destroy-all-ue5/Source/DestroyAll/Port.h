#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "Port.generated.h"

namespace DA { struct City; }
class UInstancedStaticMeshComponent;
class ACameraActor;
UCLASS()
class APortMode : public AGameModeBase
{
 GENERATED_BODY()
public:
 APortMode();
};

UCLASS()
class APortHUD : public AHUD
{
 GENERATED_BODY()
public:
 virtual void BeginPlay() override;
 virtual void EndPlay(const EEndPlayReason::Type Reason) override;
 virtual void DrawHUD() override;
private:
 DA::City* WorldState = nullptr;
 UPROPERTY() TObjectPtr<ACameraActor> ViewCamera;
 UPROPERTY() TArray<TObjectPtr<UStaticMesh>> Models;
 UPROPERTY() TObjectPtr<UMaterialInterface> BasePaint;
 TMap<int64,UInstancedStaticMeshComponent*> Groups;
 void RenderLayer(int32 Layer);
 void PlayEffect(int32 Index);
 int32 Screen=1, Revision=-1;
 FVector LastArm=FVector::ZeroVector;
 bool AutoFire=false;
 float DragPixels=0;
 int32 TouchRole[10]={};
 FVector2D PreviousTouch[10]={};
 float LastX=999, LastZ=999, Zoom=1, Volume=.4f;
};
