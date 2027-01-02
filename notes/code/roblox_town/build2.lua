for _,n in ipairs({"TestCube","Town","Cast","SpawnLocation"}) do local o=workspace:FindFirstChild(n) if o then o:Destroy() end end
local L=game:GetService("Lighting") L.ClockTime=14 L.Brightness=3 L.GlobalShadows=true L.OutdoorAmbient=Color3.fromRGB(150,150,160)
local T=Instance.new("Folder",workspace) T.Name="Town"
local function P(sz,cf,col,mat,shape) local p=Instance.new("Part") p.Anchored=true p.Size=sz p.CFrame=cf p.Color=col p.Material=mat or Enum.Material.SmoothPlastic p.TopSurface=0 p.BottomSurface=0 if shape then p.Shape=shape end p.Parent=T return p end
local V,C,RGB=Vector3.new,CFrame.new,Color3.fromRGB
P(V(600,1,600),C(0,0.5,0),RGB(90,170,70),Enum.Material.Grass)
P(V(600,0.2,24),C(0,1.1,0),RGB(70,70,75),Enum.Material.Asphalt)
for _,z in ipairs({-15,15}) do P(V(600,0.6,6),C(0,1.3,z),RGB(190,190,185),Enum.Material.Concrete) end
for i=-200,200,20 do P(V(8,0.25,1),C(i,1.25,0),RGB(240,230,120)) end
local cols={RGB(235,110,100),RGB(250,205,100),RGB(120,170,235),RGB(190,130,220),RGB(120,210,160),RGB(250,160,90)}
for side=-1,1,2 do for i=-5,5 do
 local h=18+((i*7+side*3)%3)*6 local x=i*24 local z=side*34 local col=cols[(i+side*2)%6+1]
 P(V(20,h,16),C(x,1+h/2,z),col)
 P(V(22,2,18),C(x,2+h,z),RGB(150,60,50))
 P(V(4,7,0.4),C(x,4.5,z-side*8.1),RGB(110,70,40))
 for fy=7,h-3,7 do for _,fx in ipairs({-6,6}) do P(V(4,4,0.4),C(x+fx,1+fy,z-side*8.1),RGB(255,245,190),Enum.Material.Neon) end end
end end
for i=-5,5 do for _,z in ipairs({-21,21}) do
 P(V(1.2,6,1.2),C(i*24+12,4,z),RGB(110,80,50),Enum.Material.Wood)
 P(V(6,6,6),C(i*24+12,9,z),RGB(60,150,60),Enum.Material.Grass,Enum.PartType.Ball)
end end
local Cast=Instance.new("Folder",workspace) Cast.Name="Cast"
_G.MK=function(name,pos,yaw,shirt,pants,skin,hair,hat)
 local m=Instance.new("Model") m.Name=name
 local function Q(sz,off,col,nm) local p=Instance.new("Part") p.Name=nm p.Anchored=true p.CanCollide=false p.Size=sz p.Color=col p.TopSurface=0 p.BottomSurface=0 p.CFrame=C(pos)*CFrame.Angles(0,math.rad(yaw),0)*C(off) p.Parent=m return p end
 Q(V(1,2,1),V(-0.5,1,0),pants,"LL") Q(V(1,2,1),V(0.5,1,0),pants,"RL")
 local t=Q(V(2,2,1),V(0,3,0),shirt,"Torso")
 Q(V(1,2,1),V(-1.5,3,0),shirt,"LA") Q(V(1,2,1),V(1.5,3,0),shirt,"RA")
 local h=Q(V(2,1,1),V(0,4.5,0),skin,"Head") local sm=Instance.new("SpecialMesh",h) sm.MeshType=Enum.MeshType.Head sm.Scale=V(1.25,1.25,1.25)
 local d=Instance.new("Decal",h) d.Texture="rbxasset://textures/face.png" d.Face=Enum.NormalId.Front
 if hair then Q(V(2.1,0.5,1.2),V(0,5.15,0),hair,"Hair") end
 if hat then Q(V(1.4,1.2,1.2),V(0,5.6,0),hat,"Hat") Q(V(2.2,0.2,1.8),V(0,5.05,0),hat,"Brim") end
 m.PrimaryPart=t m.WorldPivot=C(pos)*CFrame.Angles(0,math.rad(yaw),0) m.Parent=Cast return m
end
local S=RGB(255,214,170) local S2=RGB(200,140,100) local S3=RGB(140,90,60)
_G.MK("Teacher",V(-100,1.6,8),180,RGB(200,70,70),RGB(50,50,80),S,RGB(130,130,130))
P(V(8,5,0.4),C(-100,6,12),RGB(40,100,60))
P(V(3,0.4,3),C(-95,3.2,8),RGB(150,95,45),Enum.Material.Wood) P(V(3,3,0.4),C(-95,4.9,9.3),RGB(150,95,45),Enum.Material.Wood)
for _,o in ipairs({V(-1.2,0,-1.2),V(1.2,0,-1.2),V(-1.2,0,1.2),V(1.2,0,1.2)}) do P(V(0.4,1.6,0.4),C(V(-95,2.3,8)+o),RGB(120,75,35),Enum.Material.Wood) end
_G.MK("Dentist",V(-50,1.6,8),180,RGB(240,240,250),RGB(60,60,80),S2,RGB(60,40,30))
P(V(0.5,3.5,0.5),C(-46,3.4,8),RGB(80,170,255)) P(V(0.7,1,0.7),C(-46,5.6,8),RGB(255,255,255))
_G.MK("Mom",V(0,1.6,8),180,RGB(240,120,170),RGB(60,90,160),RGB(250,200,160),RGB(110,60,30))
_G.MK("Me",V(5,1.6,8),180,RGB(250,200,40),RGB(40,80,200),S2,RGB(30,20,10))
_G.MK("Friend",V(50,1.6,8),180,RGB(90,200,120),RGB(50,50,60),S3,RGB(40,30,20))
_G.MK("Me2",V(56,1.6,8),180,RGB(250,200,40),RGB(40,80,200),S2,RGB(255,60,170))
local hm=P(V(3,2,2),C(44,2.6,6),RGB(210,150,80)) hm.Shape=Enum.PartType.Ball hm.Size=V(2.2,2.2,2.2) hm.Name="Hamster"
_G.MK("Mayor",V(100,4.6,8),180,RGB(35,35,50),RGB(35,35,50),S,nil,RGB(25,25,25))
P(V(4,3,3),C(100,2.5,6.5),RGB(120,60,160))
local ah=P(V(10,10,10),C(112,1,6),RGB(170,120,70),Enum.Material.Sand,Enum.PartType.Ball) ah.Name="Anthill"
for i,x in ipairs({-130,-124,-118,-112}) do _G.MK("Crowd"..i,V(x,1.6,8),180,cols[i],RGB(50,50,70),({S,S2,S3,S})[i],RGB(40,30,20)) end
_G.ORIG=nil for _,m in ipairs(workspace.Cast:GetChildren()) do m:PivotTo(m:GetPivot()*CFrame.Angles(0,math.pi,0)) end

local pk=Instance.new("Part",T) pk.Name="Pocket" pk.Anchored=true pk.Size=V(0.9,0.7,0.1) pk.Color=RGB(200,150,20) pk.Position=V(4.5,4.3,7.42) local bl=Instance.new("Part",T) bl.Name="Blk" bl.Anchored=true bl.Size=V(40,40,0.2) bl.Color=Color3.new(0,0,0) bl.Position=V(0,-50,0)
_G.ORIG={} for _,m in ipairs(workspace.Cast:GetChildren()) do _G.ORIG[m.Name]=m:GetPivot() end print("BUILD2 OK")
