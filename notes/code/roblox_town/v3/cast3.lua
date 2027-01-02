local Cast=workspace.Cast Cast:ClearAllChildren()
local V,C,RGB=Vector3.new,CFrame.new,Color3.fromRGB local PL=game:GetService("Players")
local function MK(name,pos,shirt,pants,skin,hair,scale)
 local d=Instance.new("HumanoidDescription") d.HeadColor=skin d.TorsoColor=shirt d.LeftArmColor=shirt d.RightArmColor=shirt d.LeftLegColor=pants d.RightLegColor=pants
 if hair then d.HairAccessory=hair end
 local m=PL:CreateHumanoidModelFromDescription(d,Enum.HumanoidRigType.R15) m.Name=name
 local h=m:FindFirstChildOfClass("Humanoid") h.DisplayDistanceType=Enum.HumanoidDisplayDistanceType.None h.HealthDisplayType=Enum.HumanoidHealthDisplayType.AlwaysOff
 for _,acc in ipairs(m:GetChildren()) do if acc:IsA("Accessory") then local hd=acc:FindFirstChild("Handle") local at=hd and hd:FindFirstChildOfClass("Attachment") local t
  if at then for _,x in ipairs(m:GetDescendants()) do if x:IsA("Attachment") and x.Name==at.Name and x.Parent~=hd then t=x break end end end
  if t then for _,w in ipairs(hd:GetChildren()) do if w:IsA("JointInstance") or w:IsA("WeldConstraint") then w:Destroy() end end hd.CFrame=t.WorldCFrame*at.CFrame:Inverse() local wc=Instance.new("WeldConstraint",hd) wc.Part0=hd wc.Part1=t.Parent end end end
 if not m.Head:FindFirstChildOfClass("Decal") then local dc=Instance.new("Decal",m.Head) dc.Name="face" dc.Texture="rbxasset://textures/face.png" end
 for _,p in ipairs(m:GetDescendants()) do if p:IsA("BasePart") then p.Anchored=false p.CanCollide=false p.Massless=true end end
 m.HumanoidRootPart.Anchored=true
 if not h:FindFirstChildOfClass("Animator") then Instance.new("Animator",h) end
 m.Parent=Cast
 local hrp=m.HumanoidRootPart m.PrimaryPart=hrp hrp.PivotOffset=C(0,-(hrp.Size.Y/2+h.HipHeight),0)
 m:PivotTo(C(pos)) if scale then m:ScaleTo(scale) end
 return m
end
local S1,S2,S3=RGB(255,214,170),RGB(200,140,100),RGB(140,90,60)
MK("Phone",V(-30,0.5,-11),RGB(120,120,130),RGB(40,40,50),S1,"376548738")
MK("Girl",V(1,0,8.6),RGB(255,180,60),RGB(80,60,140),S2,"451220849")
MK("Grandma",V(-1.5,0,8.8),RGB(150,110,170),RGB(90,80,100),S1,"63690008")
MK("Leo",V(120,0,0),RGB(250,200,40),RGB(40,80,200),S2,"376548738")
MK("Mia",V(127,0,3.2),RGB(230,90,110),RGB(60,60,80),S1,"451220849")
local kc={RGB(90,200,120),RGB(120,170,235),RGB(190,130,220),RGB(250,160,90),RGB(120,120,130)}
local hs={"63690008","451220849","376548738","63690008","451220849"}
for i=1,5 do MK("Kid"..i,V(100+i*3,0,-30),kc[i],RGB(50,50,70),({S1,S2,S3,S1,S3})[i],hs[i]) end
_G.ORIG3={} for _,m in ipairs(Cast:GetChildren()) do _G.ORIG3[m.Name]={m:GetPivot(),m:GetScale()} end
print("CAST3 OK")
