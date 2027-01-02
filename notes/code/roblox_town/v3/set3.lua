local S=workspace.Set local V,C,RGB=Vector3.new,CFrame.new,Color3.fromRGB
for _,p in ipairs(S:GetChildren()) do if p.Name=="Balloon" or p.Name=="Cake1" or p.Name=="GiftBox" or p.Name=="GiftLid" then p:Destroy() end end
for _,p in ipairs(S:GetChildren()) do if p:IsA("BasePart") and ((p.Position-V(7,5,12)).Magnitude<2.2 or (p.Size.X<0.1 and p.Size.Y>5)) then p:Destroy() end end
for _,p in ipairs(S:GetChildren()) do if p:IsA("BasePart") and p.Position.X<-7 and p.Position.X>-13 and p.Position.Z>8 and p.Position.Z<13 and p.Position.Y<4 then p:Destroy() end end
S.Banner.SurfaceGui.TextLabel.Text="MAPLE STREET SCHOOL" S.Banner.Color=RGB(60,120,220)
local function P(sz,cf,col,mat,shape,name) local p=Instance.new("Part") p.Anchored=true p.Size=sz p.CFrame=cf p.Color=col p.Material=mat or Enum.Material.SmoothPlastic p.TopSurface=0 p.BottomSurface=0 if shape then p.Shape=shape end if name then p.Name=name end p.Parent=S return p end
local WD=Enum.Material.WoodPlanks
-- grandma table food
for i=0,2 do P(V(0.8,0.6,0.8),C(1+i*2,3.55,12),({RGB(230,120,60),RGB(120,200,90),RGB(250,220,120)})[i+1],Enum.Material.SmoothPlastic,Enum.PartType.Ball) end
-- phone for neighbor
P(V(0.15,0.9,0.5),C(0,-40,0),RGB(20,20,25),Enum.Material.SmoothPlastic,nil,"Phone")
-- CLASSROOM at O=(120,0,0)
local O=V(120,0,0)
P(V(44,1,40),C(O+V(0,-0.45,0)),RGB(170,120,80),WD)
P(V(44,16,1),C(O+V(0,8,-18)),RGB(230,220,195)) P(V(44,16,1),C(O+V(0,8,20)),RGB(230,220,195))
P(V(1,16,40),C(O+V(-22,8,0)),RGB(230,220,195))
-- right wall with windows
P(V(1,4,40),C(O+V(22,2,0)),RGB(230,220,195)) P(V(1,3,40),C(O+V(22,14.5,0)),RGB(230,220,195))
for z=-18,20,8 do P(V(1,9,1.6),C(O+V(22,8.5,z)),RGB(230,220,195)) end
for z=-14,16,8 do P(V(0.3,8.6,6),C(O+V(22.3,8.5,z)),RGB(200,230,255),Enum.Material.Glass).Transparency=0.55 end
P(V(44,1,40),C(O+V(0,16.5,0)),RGB(245,245,240))
for _,x in ipairs({-10,10}) do for _,z in ipairs({-8,4,14}) do local l=P(V(6,0.3,1.5),C(O+V(x,15.9,z)),RGB(255,255,245),Enum.Material.Neon) local pl=Instance.new("PointLight",l) pl.Range=28 pl.Brightness=1.6 pl.Color=RGB(255,245,225) pl.Shadows=true end end
-- blackboard on front wall (students face -z)
P(V(20,7,0.3),C(O+V(0,8,-17.35)),RGB(40,70,55)) P(V(20.6,0.4,0.6),C(O+V(0,4.4,-17.2)),RGB(150,110,70),WD)
local bb=P(V(14,3,0.1),C(O+V(0,9,-17.15)),RGB(40,70,55),Enum.Material.SmoothPlastic,nil,"BoardText") bb.Transparency=1
local g=Instance.new("SurfaceGui",bb) g.Face=Enum.NormalId.Back g.SizingMode=Enum.SurfaceGuiSizingMode.PixelsPerStud g.PixelsPerStud=40 local t=Instance.new("TextLabel",g) t.Size=UDim2.fromScale(1,1) t.BackgroundTransparency=1 t.Text="Tell the truth!" t.TextScaled=true t.Font=Enum.Font.PatrickHand t.TextColor3=Color3.new(1,1,1)
-- teacher desk
P(V(6,0.4,3),C(O+V(-10,3,-12)),RGB(140,95,60),WD) P(V(6,2.6,0.3),C(O+V(-10,1.5,-10.6)),RGB(120,80,50),WD)
-- posters
for i,col in ipairs({RGB(255,120,120),RGB(120,200,255),RGB(255,220,100)}) do P(V(0.2,3,2.4),C(O+V(-21.4,9,-8+i*6)),col) end
-- student desks 3x3
_G.DESK={}
for ci,x in ipairs({-7,0,7}) do for ri,z in ipairs({-4,2,8}) do
 local top=P(V(3.2,0.3,2.2),C(O+V(x,2.7,z)),RGB(205,160,110),WD,nil,"Desk"..ci..ri)
 for _,o in ipairs({V(-1.4,0,-0.9),V(1.4,0,-0.9),V(-1.4,0,0.9),V(1.4,0,0.9)}) do P(V(0.2,2.6,0.2),C(O+V(x,1.35,z)+o),RGB(90,90,95)) end
 P(V(2,0.3,2),C(O+V(x,1.6,z+1.9)),RGB(60,110,200)) P(V(2,2.2,0.3),C(O+V(x,2.8,z+2.9)),RGB(60,110,200))
 for _,o in ipairs({V(-0.8,0,-0.8),V(0.8,0,-0.8),V(-0.8,0,0.8),V(0.8,0,0.8)}) do P(V(0.15,1.5,0.15),C(O+V(x,0.8,z+1.9)+o),RGB(90,90,95)) end
 _G.DESK[ci..ri]=O+V(x,0,z)
end end
local note=P(V(0.9,0.05,0.7),C(O+V(0.3,2.88,2)),RGB(255,255,245),Enum.Material.SmoothPlastic,nil,"Note")
-- sparkle emitter
local sp=P(V(0.2,0.2,0.2),C(0,-30,0),RGB(255,255,255),Enum.Material.SmoothPlastic,nil,"Spark") sp.Transparency=1
local e=Instance.new("ParticleEmitter",sp) e.Rate=0 e.Texture="rbxasset://textures/particles/sparkles_main.dds" e.Lifetime=NumberRange.new(0.6,1.1) e.Speed=NumberRange.new(3,7) e.SpreadAngle=Vector2.new(180,180) e.Color=ColorSequence.new(RGB(255,225,120)) e.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,0.6),NumberSequenceKeypoint.new(1,0)}) e.LightEmission=1
print("SET3 OK")
