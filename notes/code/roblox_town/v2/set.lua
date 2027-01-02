for _,n in ipairs({"Town","Cast","Set","AvTest","TestCube"}) do local o=workspace:FindFirstChild(n) if o then o:Destroy() end end
local L=game:GetService("Lighting") L:ClearAllChildren() L.ClockTime=16.3 L.Brightness=2.6 L.GlobalShadows=true L.Ambient=Color3.fromRGB(70,60,80) L.OutdoorAmbient=Color3.fromRGB(150,140,160) L.EnvironmentDiffuseScale=1 L.EnvironmentSpecularScale=0.5
local a=Instance.new("Atmosphere",L) a.Density=0.28 a.Haze=1.2 a.Color=Color3.fromRGB(255,220,200) a.Decay=Color3.fromRGB(150,120,160)
local b=Instance.new("BloomEffect",L) b.Intensity=0.6 b.Size=30 b.Threshold=1.6
local cc=Instance.new("ColorCorrectionEffect",L) cc.Saturation=0.18 cc.Contrast=0.08 cc.TintColor=Color3.fromRGB(255,245,235)
local sr=Instance.new("SunRaysEffect",L) sr.Intensity=0.06
local S=Instance.new("Folder",workspace) S.Name="Set"
local V,C,RGB=Vector3.new,CFrame.new,Color3.fromRGB
local function P(sz,cf,col,mat,shape,name) local p=Instance.new("Part") p.Anchored=true p.Size=sz p.CFrame=cf p.Color=col p.Material=mat or Enum.Material.SmoothPlastic p.TopSurface=0 p.BottomSurface=0 if shape then p.Shape=shape end if name then p.Name=name end p.Parent=S return p end
local SM,WD,GR,NE,CO=Enum.Material.SmoothPlastic,Enum.Material.WoodPlanks,Enum.Material.Grass,Enum.Material.Neon,Enum.Material.Concrete
P(V(400,1,400),C(0,-0.5,0),RGB(95,175,75),GR)
P(V(400,0.2,14),C(0,0.1,-20),RGB(65,65,72),Enum.Material.Asphalt)
P(V(400,0.5,5),C(0,0.25,-11),RGB(200,200,195),CO) P(V(400,0.5,5),C(0,0.25,-29),RGB(200,200,195),CO)
for i=-100,100,12 do P(V(6,0.22,0.6),C(i,0.22,-20),RGB(245,230,120)) end
-- white picket fence
for x=-40,40,2 do P(V(0.5,3,0.3),C(x,1.5,-8),RGB(250,250,250)) end P(V(82,0.4,0.2),C(0,2.2,-8),RGB(250,250,250)) P(V(82,0.4,0.2),C(0,1,-8),RGB(250,250,250))
-- house backdrop
P(V(44,22,14),C(0,11,34),RGB(255,225,200),Enum.Material.Brick)
P(V(48,3,18),C(0,23.5,34),RGB(170,70,60))
P(V(6,10,0.5),C(0,5,26.8),RGB(120,80,55),WD)
for _,x in ipairs({-14,-7,7,14}) do for _,y in ipairs({7,16}) do P(V(4.5,5,0.4),C(x,y,26.8),RGB(255,240,190),NE) P(V(5.3,5.8,0.2),C(x,y,26.9),RGB(255,255,255)) end end
-- banner
local bn=P(V(22,3,0.3),C(0,19.5,26.6),RGB(255,90,150),SM,nil,"Banner") local g=Instance.new("SurfaceGui",bn) g.Face=Enum.NormalId.Front g.SizingMode=Enum.SurfaceGuiSizingMode.PixelsPerStud g.PixelsPerStud=40
local tl=Instance.new("TextLabel",g) tl.Size=UDim2.fromScale(1,1) tl.BackgroundTransparency=1 tl.Text="HAPPY BIRTHDAY!" tl.TextScaled=true tl.Font=Enum.Font.FredokaOne tl.TextColor3=Color3.new(1,1,1)
-- garlands / string lights
for i=0,20 do local x=-20+i*2 local y=17+math.sin(i/20*math.pi)*-1.5 P(V(0.6,0.6,0.6),C(x,y,26.4),({RGB(255,80,80),RGB(255,220,60),RGB(80,180,255),RGB(120,230,120)})[i%4+1],NE,Enum.PartType.Ball) end
-- trees
for _,x in ipairs({-34,-26,26,34}) do P(V(1.6,8,1.6),C(x,4,18),RGB(110,75,45),WD) P(V(9,9,9),C(x,10,18),RGB(70,160,70),GR,Enum.PartType.Ball) end
-- party table with cloth
P(V(12,0.5,5),C(4,3,12),RGB(255,255,255),Enum.Material.Fabric,nil,"TableTop")
for _,o in ipairs({V(-5.5,0,-2),V(5.5,0,-2),V(-5.5,0,2),V(5.5,0,2)}) do P(V(0.4,3,0.4),C(V(4,1.5,12)+o),RGB(200,200,200)) end
P(V(12.2,1.2,5.2),C(4,2.5,12),RGB(255,150,190),Enum.Material.Fabric)
-- big cake
P(V(1,3.2,3.2),C(7,4.1,12)*CFrame.Angles(0,0,math.rad(90)),RGB(250,240,230),SM,Enum.PartType.Cylinder,"Cake1")
P(V(1,2.4,2.4),C(7,5.0,12)*CFrame.Angles(0,0,math.rad(90)),RGB(255,170,200),SM,Enum.PartType.Cylinder)
P(V(0.2,2.5,2.5),C(7,5.55,12)*CFrame.Angles(0,0,math.rad(90)),RGB(255,255,255),SM,Enum.PartType.Cylinder)
for i=0,5 do local an=i/6*math.pi*2 P(V(0.15,0.7,0.15),C(7+math.cos(an)*0.8,5.95,12+math.sin(an)*0.8),RGB(120,200,255)) P(V(0.18,0.25,0.18),C(7+math.cos(an)*0.8,6.4,12+math.sin(an)*0.8),RGB(255,200,60),NE,Enum.PartType.Ball) end
-- plates, cups
for i=0,3 do P(V(0.1,1.1,1.1),C(0+i*1.6,3.3,11)*CFrame.Angles(0,0,math.rad(90)),RGB(255,255,255),SM,Enum.PartType.Cylinder) end
-- gifts
local function gift(pos,sz,col,name) local p=P(sz,C(pos+V(0,sz.Y/2,0)),col,SM,nil,name) P(V(sz.X+0.02,sz.Y+0.02,0.3),C(pos+V(0,sz.Y/2,0)),RGB(255,230,80)) P(V(0.3,sz.Y+0.02,sz.Z+0.02),C(pos+V(0,sz.Y/2,0)),RGB(255,230,80)) return p end
gift(V(-9,0,10),V(2,2,2),RGB(90,140,255)) gift(V(-11,0,11),V(1.6,1.2,1.6),RGB(255,120,120)) gift(V(-10,2,10.2),V(1.2,1,1.2),RGB(140,230,140))
local gb=P(V(1.8,1.6,1.8),C(-4,0.8,4.2),RGB(255,110,200),SM,nil,"GiftBox") local gl=P(V(2,0.4,2),C(-4,1.8,4.2),RGB(255,230,80),SM,nil,"GiftLid")
-- balloons
local bcols={RGB(255,70,90),RGB(255,210,50),RGB(80,170,255),RGB(170,110,255),RGB(90,220,140)}
for i=1,14 do local x=({-12,-11,-13,14,15,13,-2,-3,10,11,-18,18,-17,17})[i] local z=({9,11,10,9,11,10,16,17,16,17,14,14,6,6})[i] local h=7+(i%3)
 local bb=P(V(1.6,1.9,1.6),C(x,h,z),bcols[i%5+1],SM,Enum.PartType.Ball,"Balloon") bb.Reflectance=0.08
 P(V(0.06,h-0.9,0.06),C(x,(h-0.9)/2,z),RGB(240,240,240)) end
-- street sidewalk props: lamp posts
for _,x in ipairs({-36,-12,12,36}) do P(V(0.5,9,0.5),C(x,4.5,-13.5),RGB(50,50,55)) P(V(1.4,0.8,1.4),C(x,9.2,-13.5),RGB(255,240,200),NE) end
-- hamster
local H=Instance.new("Model",S) H.Name="Hamster"
local function HP(sz,off,col,shape) local p=Instance.new("Part") p.Anchored=true p.Size=sz p.CFrame=C(V(-14,0,-17)+off) p.Color=col p.Material=SM p.TopSurface=0 p.BottomSurface=0 if shape then p.Shape=shape end p.Parent=H return p end
HP(V(3.2,2.2,2.2),V(0,1.2,0),RGB(215,155,85),Enum.PartType.Ball).Name="Body" HP(V(1.6,1.5,1.5),V(1.6,1.5,0),RGB(230,175,110),Enum.PartType.Ball)
HP(V(0.6,0.6,0.6),V(1.7,2.3,0.55),RGB(240,160,150),Enum.PartType.Ball) HP(V(0.6,0.6,0.6),V(1.7,2.3,-0.55),RGB(240,160,150),Enum.PartType.Ball)
HP(V(0.25,0.25,0.25),V(2.3,1.7,0.35),RGB(20,20,20),Enum.PartType.Ball) HP(V(0.25,0.25,0.25),V(2.3,1.7,-0.35),RGB(20,20,20),Enum.PartType.Ball) HP(V(0.2,0.2,0.2),V(2.4,1.4,0),RGB(255,120,140),Enum.PartType.Ball)
H.WorldPivot=C(-14,0,-17)
local pe=P(V(0.2,0.2,0.2),C(0,-30,0),RGB(255,255,255),SM,nil,"Poof") pe.Transparency=1
local em=Instance.new("ParticleEmitter",pe) em.Rate=0 em.Texture="rbxasset://textures/particles/smoke_main.dds" em.Lifetime=NumberRange.new(0.4,0.7) em.Speed=NumberRange.new(6,10) em.SpreadAngle=Vector2.new(180,180) em.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,1.2),NumberSequenceKeypoint.new(1,0)}) em.Color=ColorSequence.new(Color3.new(1,1,1)) em.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,0.1),NumberSequenceKeypoint.new(1,1)})
local bl=P(V(60,60,0.2),C(0,-60,0),RGB(0,0,0),SM,nil,"Blk")
print("SET OK")
