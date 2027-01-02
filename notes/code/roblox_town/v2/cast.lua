local Cast=workspace:FindFirstChild("Cast") or Instance.new("Folder",workspace) Cast.Name="Cast" Cast:ClearAllChildren()
local V,C,RGB=Vector3.new,CFrame.new,Color3.fromRGB local PL=game:GetService("Players")
local function MK(name,pos,shirt,pants,skin,hair,scale)
 local d=Instance.new("HumanoidDescription") d.HeadColor=skin d.TorsoColor=shirt d.LeftArmColor=shirt d.RightArmColor=shirt d.LeftLegColor=pants d.RightLegColor=pants
 if hair then d.HairAccessory=hair end
 local m=PL:CreateHumanoidModelFromDescription(d,Enum.HumanoidRigType.R15) m.Name=name
 local h=m:FindFirstChildOfClass("Humanoid") h.DisplayDistanceType=Enum.HumanoidDisplayDistanceType.None h.HealthDisplayType=Enum.HumanoidHealthDisplayType.AlwaysOff
 local head=m.Head
 for _,acc in ipairs(m:GetChildren()) do if acc:IsA("Accessory") then local hd=acc:FindFirstChild("Handle") local at=hd and hd:FindFirstChildOfClass("Attachment") local t
  if at then for _,x in ipairs(m:GetDescendants()) do if x:IsA("Attachment") and x.Name==at.Name and x.Parent~=hd then t=x break end end end
  if t then for _,w in ipairs(hd:GetChildren()) do if w:IsA("JointInstance") or w:IsA("WeldConstraint") then w:Destroy() end end hd.CFrame=t.WorldCFrame*at.CFrame:Inverse() local wc=Instance.new("WeldConstraint",hd) wc.Part0=hd wc.Part1=t.Parent end end end
 if not head:FindFirstChildOfClass("Decal") then local dc=Instance.new("Decal",head) dc.Name="face" dc.Texture="rbxasset://textures/face.png" end
 for _,p in ipairs(m:GetDescendants()) do if p:IsA("BasePart") then p.Anchored=false p.CanCollide=false p.Massless=true end end
 m.HumanoidRootPart.Anchored=true
 local an=h:FindFirstChildOfClass("Animator") or Instance.new("Animator",h)
 m.Parent=Cast
 local hrp=m.HumanoidRootPart local feet=hrp.Position-V(0,hrp.Size.Y/2+h.HipHeight,0)
 m.PrimaryPart=hrp hrp.PivotOffset=C(0,-(hrp.Size.Y/2+h.HipHeight),0)
 m:PivotTo(C(pos)) if scale then m:ScaleTo(scale) end
 return m
end
local S1,S2,S3=RGB(255,214,170),RGB(200,140,100),RGB(140,90,60)
MK("Neighbor",V(-30,0.5,-11),RGB(120,120,130),RGB(40,40,50),S1,"376548738")
MK("Me",V(-6,0,1),RGB(250,200,40),RGB(40,80,200),S2,"376548738")
MK("Friend",V(-4,0,6),RGB(90,200,120),RGB(50,50,60),S3,"63690008")
MK("Teacher",V(2,0,8.6),RGB(120,90,200),RGB(60,60,80),S1,"451220849")
MK("Mom",V(2,0,4),RGB(240,120,170),RGB(60,90,160),RGB(250,200,160),"451220849")
MK("Baby",V(4,0,4),RGB(120,200,255),RGB(255,255,255),S2,nil,0.55)
_G.ORIG2={} for _,m in ipairs(Cast:GetChildren()) do _G.ORIG2[m.Name]={m:GetPivot(),m:GetScale()} end
print("CAST2 OK")
