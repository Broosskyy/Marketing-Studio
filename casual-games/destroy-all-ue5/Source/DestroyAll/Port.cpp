#include "Port.h"
#include "City.h"
#include "Profiles.h"
#include "MeshDescription.h"
#include "StaticMeshAttributes.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/Canvas.h"
#include "Engine/DirectionalLight.h"
#include "Engine/SkyLight.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundWaveProcedural.h"
#include "Modules/ModuleManager.h"

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, DestroyAll, "DestroyAll");

// Convert the shared lofts to instanced runtime meshes, retaining hard edges.
static UStaticMesh* BuildPortModel(UObject* Outer,int32 Kind)
{
 DA::Profile Profile;
 Profile.build(Kind);
 FMeshDescription Description;
 FStaticMeshAttributes Attributes(Description);
 Attributes.Register();
 auto Positions=Attributes.GetVertexPositions();
 auto Normals=Attributes.GetVertexInstanceNormals();
 auto Tangents=Attributes.GetVertexInstanceTangents();
 auto Signs=Attributes.GetVertexInstanceBinormalSigns();
 auto UVs=Attributes.GetVertexInstanceUVs();
 UVs.SetNumChannels(1);
 const auto Group=Description.CreatePolygonGroup();
 for(int32 I=0;I<Profile.count;I+=3)
 {
  for(int32 Side=0;Side<(Kind==6?2:1);Side++)
  {
   FVector3f P[3];
   for(int32 J=0;J<3;J++)
   {
    auto V=Profile.points[I+(Side?2-J:J)];
    P[J]=FVector3f(-V.z,V.x,V.y)*100.f;
   }
   const FVector3f N=FVector3f::CrossProduct(P[2]-P[0],P[1]-P[0]).GetSafeNormal();
   TArray<FVertexInstanceID> Face;
   for(int32 J=0;J<3;J++)
   {
    auto Vertex=Description.CreateVertex();
    Positions[Vertex]=P[J];
    auto Corner=Description.CreateVertexInstance(Vertex);
    Normals[Corner]=N;
    Tangents[Corner]=(P[1]-P[0]).GetSafeNormal();
    Signs[Corner]=1;
    UVs.Set(Corner,0,FVector2f(J==1?1.f:0.f,J==2?1.f:0.f));
    Face.Add(Corner);
   }
   Description.CreateTriangle(Group,Face);
  }
 }
 auto* Model=NewObject<UStaticMesh>(Outer);
 Model->GetStaticMaterials().Add(FStaticMaterial());
 UStaticMesh::FBuildMeshDescriptionsParams Params;
 Params.bFastBuild=true;
 Params.bBuildSimpleCollision=false;
 TArray<const FMeshDescription*> Descriptions{&Description};
 Model->BuildFromMeshDescriptions(Descriptions,Params);
 return Model;
}

APortMode::APortMode()
{
 DefaultPawnClass=nullptr;
 HUDClass=APortHUD::StaticClass();
}

void APortHUD::BeginPlay()
{
 Super::BeginPlay();
 SetActorHiddenInGame(false);
 WorldState=new DA::City();
 WorldState->init();
 auto* World=GetWorld();
 ViewCamera=World->SpawnActor<ACameraActor>();
 ViewCamera->GetCameraComponent()->bConstrainAspectRatio=false;
 ViewCamera->GetCameraComponent()->SetFieldOfView(83);
 ViewCamera->SetActorLocationAndRotation(FVector(-1037,0,653),FRotator(-19.48,0,0));
 PlayerOwner->bAutoManageActiveCameraTarget=false;
 PlayerOwner->SetViewTarget(ViewCamera);
 PlayerOwner->bShowMouseCursor=false;
 FInputModeGameOnly Input;
 Input.SetConsumeCaptureMouseDown(false);
 PlayerOwner->SetInputMode(Input);
 auto* Day=World->SpawnActor<ADirectionalLight>();
 auto* Key=CastChecked<UDirectionalLightComponent>(Day->GetLightComponent());
 Key->SetMobility(EComponentMobility::Movable);
 Key->SetIntensity(4);
 Key->SetLightColor(FLinearColor(1,.9,.76));
 Day->SetActorRotation(FRotator(-56,50,0));
 auto* Sky=World->SpawnActor<ASkyLight>();
 Sky->GetLightComponent()->SetMobility(EComponentMobility::Movable);
 Sky->GetLightComponent()->SetIntensity(1.7);
 Sky->GetLightComponent()->RecaptureSky();
 for(const TCHAR* Name:{TEXT("Cube"),TEXT("Cube"),TEXT("Cylinder"),TEXT("Sphere")})
 {
  const FString Path=FString(TEXT("/Engine/BasicShapes/"))+Name+TEXT(".")+Name;
  Models.Add(LoadObject<UStaticMesh>(nullptr,*Path));
 }
 for(int32 Kind=4;Kind<=6;Kind++)Models.Add(BuildPortModel(this,Kind));
 BasePaint=LoadObject<UMaterialInterface>(nullptr,TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
 RenderLayer(0);
}
void APortHUD::EndPlay(const EEndPlayReason::Type Reason)
{
 delete WorldState;
 WorldState=nullptr;
 if(IsValid(ViewCamera))ViewCamera->Destroy();
 Super::EndPlay(Reason);
}
void APortHUD::RenderLayer(int32 Layer)
{
 auto& C=*WorldState;
 if(Layer==0)C.terrain();
 else if(Layer==1)C.buildings();
 else C.actors();
 TMap<int64,TArray<FTransform>> Batches;
 for(int32 i=0;i<C.n;i++)
 {
  const auto& P=C.shapes[i];
  const int64 ID=(int64(Layer)<<32)|(int64(P.kind)<<24)|P.color;
  const FVector Pos(-100*P.z,100*P.x,100*P.y);
  const FQuat Rotation=FQuat(FVector::UpVector,-P.yaw)*FQuat(FVector::RightVector,P.pitch)*FQuat(-FVector::ForwardVector,P.roll);
  Batches.FindOrAdd(ID).Emplace(Rotation,Pos,FVector(P.d,P.w,P.h));
 }
 for(auto& Pair:Groups)if((Pair.Key>>32)==Layer)Pair.Value->ClearInstances();
 for(auto& Pair:Batches)
 {
  auto*& Mesh=Groups.FindOrAdd(Pair.Key);
  if(!Mesh)
  {
   Mesh=NewObject<UInstancedStaticMeshComponent>(this);
   Mesh->SetMobility(EComponentMobility::Movable);
   Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
   Mesh->SetCanEverAffectNavigation(false);
   Mesh->SetStaticMesh(Models[(Pair.Key>>24)&255]);
   Mesh->SetCastShadow(Layer!=0);
   Mesh->RegisterComponent();
   if(BasePaint)
   {
    auto* Paint=UMaterialInstanceDynamic::Create(BasePaint,this);
    const int32 RGB=Pair.Key&0xffffff;
    Paint->SetVectorParameterValue(TEXT("Color"),FLinearColor::FromSRGBColor(FColor(RGB>>16,(RGB>>8)&255,RGB&255)));
    Mesh->SetMaterial(0,Paint);
   }
  }
  Mesh->AddInstances(Pair.Value,false,true,false);
 }
}
void APortHUD::PlayEffect(int32 Index)
{
 if(!Index||Volume<=0)return;
 auto* Wave=NewObject<USoundWaveProcedural>(this);
 Wave->SetSampleRate(24000);
 Wave->NumChannels=1;
 const int32 N=Index==3?11000:2900;
 Wave->Duration=N/24000.f;
 TArray<int16> Samples;
 for(int32 i=0;i<N;i++)
 {
  float t=float(i)/N;
  Samples.Add(int16((FMath::Sin((Index==3?170.f:270.f)*FMath::Sqrt(t))+.45f*FMath::FRandRange(-1,1))*18000*(1-t)*(1-t)));
 }
 Wave->QueueAudio(reinterpret_cast<const uint8*>(Samples.GetData()),N*2);
 UGameplayStatics::PlaySound2D(this,Wave,Volume);
}
void APortHUD::DrawHUD()
{
 Super::DrawHUD();
 if(!WorldState||!Canvas||!PlayerOwner)return;
 auto& C=*WorldState;
 auto& S=C.s;
 const float Width=Canvas->SizeX,Height=Canvas->SizeY;
 const float Unit=FMath::Min(Width,Height)/390.f;
 bool TouchPause=false,TouchStart=false,TouchMenu=false;
 int32 TouchKeys=0,Look=-1,Pinch=-1;
 float StickSide=0,StickForward=0,LookYaw=0,LookPitch=0;
 FVector2D TouchPoint[10];
 const FVector2D Pad(77*Unit,Height-80*Unit);
 const FVector2D Controls[]={{Width-61*Unit,Height-65*Unit},{Width-143*Unit,Height-62*Unit},
  {Width-59*Unit,Height-147*Unit},{Width-134*Unit,Height-137*Unit},{63*Unit,Height-173*Unit},{Width*.5f,32*Unit},{Width-223*Unit,Height-62*Unit}};
 if(PLATFORM_ANDROID||PLATFORM_IOS)
 {
  for(int32 I=0;I<10;I++){
   float X=0,Y=0;
   bool Press=false;
   PlayerOwner->GetInputTouchState(static_cast<ETouchIndex::Type>(I),X,Y,Press);
   int32& Role=TouchRole[I];
   if(!Press){Role=0;continue;}
   TouchPoint[I]=FVector2D(X,Y);
   if(Role==0){
    PreviousTouch[I]=TouchPoint[I];Role=99;
    if(Screen){
     if(Y<Height*.58f)TouchStart=true;
     else TouchMenu=true;
    }else{
     Role=FVector2D::Distance(TouchPoint[I],Pad)<75*Unit?1:2;
     for(int32 B=0;B<7;B++)if(FVector2D::Distance(TouchPoint[I],Controls[B])<36*Unit)Role=B+3;
     if(Role==8)TouchPause=true;
     if(Role==7)TouchKeys|=32;
     if(Role==6)TouchKeys|=S.gun==1&&S.level>=3?DA::City::Prism:S.gun?16:8;
     if(Role==9)TouchKeys|=DA::City::Ultimate;
    }
   }
   if(Role==1){
    const FVector2D Delta=(TouchPoint[I]-Pad)/(40*Unit);
    StickSide=Delta.X;StickForward=-Delta.Y;
   }
   if(Role==3)Look=I;
   if(Role==2&&(Look<0||TouchRole[Look]!=3)){if(Look<0)Look=I;else Pinch=I;}
   if(Role>=3&&Role<=5)TouchKeys|=1<<(Role-3);
  }
  if(Pinch>=0){
   const float Ratio=FVector2D::Distance(PreviousTouch[Look],PreviousTouch[Pinch])/
    FMath::Max(1.,FVector2D::Distance(TouchPoint[Look],TouchPoint[Pinch]));
   Zoom=FMath::Clamp(Zoom*Ratio,5.f/11,24.f/11);
  }else if(Look>=0){
   FVector2D Delta=(TouchPoint[Look]-PreviousTouch[Look])/Unit;
   LookYaw=Delta.X*(TouchRole[Look]==3?.0045:.007);LookPitch=Delta.Y*(TouchRole[Look]==3?.003:.005);
  }
  for(int32 I=0;I<10;I++)if(TouchRole[I])PreviousTouch[I]=TouchPoint[I];
 }
 auto Down=[this](FKey K){return int(PlayerOwner->IsInputKeyDown(K));};
 auto Tap=[this](FKey K){return PlayerOwner->WasInputKeyJustPressed(K);};
 if((TouchPause||Tap(EKeys::P))&&!S.phase)Screen=Screen?0:1;
 if(Screen)
 {
  if(TouchMenu||Tap(EKeys::O))Screen=Screen==2?1:2;
  if(Screen==2)
  {
   Volume=FMath::Clamp(Volume+.1f*(int(Tap(EKeys::Right))-int(Tap(EKeys::Left))),0.f,1.f);
   Zoom=FMath::Clamp(Zoom+.1f*(int(Tap(EKeys::Up))-int(Tap(EKeys::Down))),5.f/11,24.f/11);
  }
  else if(TouchStart||Tap(EKeys::Enter))
  {
   if(S.phase){C.init();Revision=-1;}
   Screen=0;
  }
 }
 else
 {
  const bool Left=Down(EKeys::LeftMouseButton)!=0;
  const bool Right=Down(EKeys::RightMouseButton)!=0;
  float MouseX=0,MouseY=0;
  if(Left||Right)PlayerOwner->GetInputMouseDelta(MouseX,MouseY);
  if(Tap(EKeys::LeftMouseButton))DragPixels=0;
  if(Left)DragPixels+=FMath::Abs(MouseX)+FMath::Abs(MouseY);
  if(Right&&Left)DragPixels=10;
  bool Click=PlayerOwner->WasInputKeyJustReleased(EKeys::LeftMouseButton)&&DragPixels<4;
  Zoom=FMath::Clamp(Zoom+.12f*(int(Tap(EKeys::MouseScrollDown))-int(Tap(EKeys::MouseScrollUp))),5.f/11,24.f/11);
  C.camera(GetWorld()->GetDeltaSeconds(),MouseX*.005f+LookYaw,-MouseY*.004f+LookPitch,11*Zoom);
  int Keys=int(Click||Down(EKeys::F))+2*Down(EKeys::SpaceBar)+4*Down(EKeys::Q)+8*Down(EKeys::Two)+16*Down(EKeys::One)+32*int(Tap(EKeys::E));
  if(Tap(EKeys::R))Keys|=DA::City::Ultimate;
  if(Tap(EKeys::Three))Keys|=DA::City::Prism;
  if(Tap(EKeys::T))C.equip((int(C.special.slot)+1)%(S.level>=4?3:S.level>=2?2:1));
  if(Tap(EKeys::Z))C.spend(0);
  if(Tap(EKeys::H))C.spend(1);
  if(Tap(EKeys::J))C.spend(2);
  if(Tap(EKeys::X))AutoFire=!AutoFire;
  Keys|=TouchKeys;
  if(AutoFire||PLATFORM_ANDROID||PLATFORM_IOS)Keys|=64;
  if((PLATFORM_ANDROID||PLATFORM_IOS)&&(Keys&1)){
   FVector Origin,Ray;
   if(PlayerOwner->DeprojectScreenPositionToWorld(Width*.5f,Height*.45f,Origin,Ray)){
    C.point({float(Origin.Y*.01),float(Origin.Z*.01),float(-Origin.X*.01),float(Ray.Y),float(Ray.Z),float(-Ray.X)},.24f);
    Keys|=128;
   }
  }
  int Sound=0;
  for(float Dt=FMath::Min(.1f,GetWorld()->GetDeltaSeconds());Dt>0;Dt-=1.f/60)
  {
   C.control(FMath::Min(Dt,1.f/60),StickSide+Down(EKeys::D)-Down(EKeys::A),StickForward+(Left&&Right?1:Down(EKeys::W))-Down(EKeys::S),Keys,Left,Right||Look>=0);
   Keys&=~(32|DA::City::Ultimate);
   Sound=FMath::Max(Sound,int(S.sound));
  }
  PlayEffect(Sound);
  if(S.phase)Screen=1;
 }
 const auto& V=C.view;
 FVector Arm(-V.z,V.x,V.y);
 ViewCamera->SetActorLocationAndRotation((FVector(-S.z,S.x,0)+Arm)*100,
    FRotator(-FMath::RadiansToDegrees(V.pitch),FMath::RadiansToDegrees(V.yaw),0));
 if(!Arm.Equals(LastArm,.2)||Revision!=C.version||FMath::Abs(LastX-S.x)>.4||FMath::Abs(LastZ-S.z)>.4)
 {LastArm=Arm;RenderLayer(1);Revision=C.version;LastX=S.x;LastZ=S.z;}
 RenderLayer(2);
 const float W=Canvas->SizeX,H=Canvas->SizeY;
 const FLinearColor Gold(1,.62,.01),White(1,1,1),Dark(.008,.018,.042,.92);
 auto Label=[&](FString T,float X,float Y,float Scale,FLinearColor Color)
 {DrawText(T,Color,X,Y,GEngine->GetLargeFont(),Scale,false);};
 if(PLATFORM_ANDROID||PLATFORM_IOS)
 {
  if(Screen){
   DrawRect(Dark,0,H*.2,W,H*.6);
   Label(S.phase==1?TEXT("SIEG"):S.phase==2?TEXT("OFFLINE"):TEXT("DESTROY ALL"),W*.1,H*.26,Unit*1.6f,Gold);
   Label(TEXT("Oben tippen zum Starten"),W*.1,H*.45,Unit*.8f,White);
   Label(TEXT("Unten tippen fuer Ton an/aus"),W*.1,H*.65,Unit*.75f,White);
   if(TouchMenu){Volume=Volume>0?0:.4f;Screen=1;}
   return;
  }
  DrawRect(Dark,0,0,W,52*Unit);
  Label(FString::Printf(TEXT("HP %.0f  LV %.0f"),S.hp,S.level),10*Unit,12*Unit,Unit*.68f,Gold);
  Label(FString::Printf(TEXT("Ziele %.0f/6"),S.cores),W-115*Unit,12*Unit,.68f*Unit,White);
  DrawRect(Dark,Pad.X-50*Unit,Pad.Y-50*Unit,100*Unit,100*Unit);
  DrawRect(Gold,Pad.X+(FMath::Clamp(StickSide,-1.f,1.f)*36-12)*Unit,Pad.Y-(FMath::Clamp(StickForward,-1.f,1.f)*36+12)*Unit,24*Unit,24*Unit);
  const FString Titles[]={TEXT("Feuer"),TEXT("Dash"),TEXT("Impuls"),TEXT("Waffe"),FString::Printf(TEXT("+ %.0f"),S.parts),TEXT(" II"),FString::Printf(TEXT("%.0f%%"),C.special.charge)};
  for(int32 I=0;I<7;I++){
   auto B=Controls[I];
   DrawRect(I==0?Gold:Dark,B.X-30*Unit,B.Y-27*Unit,60*Unit,54*Unit);
   Label(Titles[I],B.X-24*Unit,B.Y-8*Unit,.58f*Unit,I==0?Dark:White);
  }
  DrawRect(White,W*.5-10*Unit,H*.45-Unit,20*Unit,2*Unit);
  DrawRect(White,W*.5-Unit,H*.45-10*Unit,2*Unit,20*Unit);
  FVector Mark=Project(FVector(-S.targetZ*100,S.targetX*100,660));
  Label(TEXT("ZIEL"),FMath::Clamp(float(Mark.X),5.f,W-56*Unit),FMath::Clamp(float(Mark.Y),60*Unit,H-190*Unit),.75f*Unit,Gold);
  return;
 }
 if(Screen)
 {
  DrawRect(Dark,0,0,W*.58f,H);
  Label(TEXT("PORT AZURE    /    SEKTOR 07"),.06*W,.16*H,1,Gold);
  Label(Screen==2?TEXT("OPTIONEN"):S.phase==1?TEXT("SIEG"):S.phase==2?TEXT("OFFLINE"):TEXT("DESTROY ALL"),.06*W,.23*H,W/440,White);
  if(Screen==2)
  {
   Label(FString::Printf(TEXT("Links / Rechts     Audio %.0f %%"),100*Volume),W*.06,H*.48,1,Gold);
   Label(FString::Printf(TEXT("Auf / Ab     Kamera %.0f %%"),100*Zoom),W*.06,H*.56,1,White);
   Label(TEXT("O    Zurueck"),W*.06,H*.7,1,White);
  }else{
   Label(TEXT("ENTER    Einsatz     /     O    Optionen"),W*.06,H*.45,1.15,Gold);
   Label(TEXT("Sechs Reaktoren sprengen und Waechter besiegen"),W*.06,H*.55,.85,White);
   Label(TEXT("WASD  Laufen   F  Feuer   X  Auto   P  Pause"),W*.06,H*.64,.85,White);
   Label(TEXT("Q   Impuls     Leertaste   Rammen     1 / 2   Waffen"),W*.06,H*.71,.85,White);
   Label(TEXT("E   Upgrade    L/R   Blick / Drehen    Rad   Zoom"),W*.06,H*.78,.85,White);
  }
  return;
 }
 DrawRect(Dark,24,24,315,102);
 Label(FString::Printf(TEXT("RX-07    LV %.0f     HP %.0f"),S.level,S.hp),40,32,1,Gold);
 DrawRect(Gold,40,65,2.77*S.hp,8);
 Label(FString::Printf(TEXT("XP %.0f / %.0f     Teile %.0f"),S.xp,S.level*100,S.parts),40,84,.87,White);
 Label(FString::Printf(TEXT("Kette %.0f / 10    Schild %.0f"),S.record,S.shield),40,130,.85,Gold);
 DrawRect(Dark,W-303,24,280,83);
 Label(FString::Printf(TEXT("REAKTOREN   %.0f / 6"),S.cores),W-283,33,1,Gold);
 Label(FString::Printf(TEXT("Welle %.0fs   Kette x%.0f"),S.wave,S.combo),W-283,67,.85,White);
 Label(FString::Printf(TEXT("R   %s %.0f%%    T   Wechsel    3   Prisma ab LV 3"),C.special.slot==2?TEXT("Schwarm"):C.special.slot==1?TEXT("Stasis"):TEXT("Orbit"),C.special.charge),38,H-107,.82,Gold);
 DrawRect(Dark,24,H-72,660,54);
 Label(FString::Printf(TEXT("%s    Q %.1fs    RAMMEN %.1fs    MOD %.0f    %s"),S.gun==2?TEXT("PRISMA"):S.gun?TEXT("RAKETE"):TEXT("PULS"),FMath::Max(0.f,S.pulse),FMath::Max(0.f,S.dash),S.upgrade,S.level<2?TEXT("Rakete ab LV 2"):TEXT("2 Rakete")),40,H-59,.92,White);
 FVector P=Project(FVector(-S.targetZ*100,S.targetX*100,660));
 Label(FString::Printf(TEXT("%s %.0fm"),S.boss?TEXT("BOSS"):TEXT("ZIEL"),DA::len(S.targetX-S.x,S.targetZ-S.z)),FMath::Clamp(float(P.X),15.f,W-115),FMath::Clamp(float(P.Y),128.f,H-112),1,Gold);
}
