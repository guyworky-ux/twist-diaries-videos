local a=workspace:FindFirstChild("AvTest") if a then a:Destroy() end
local Cast=workspace.Cast Cast:ClearAllChildren()
local V,C,RGB=Vector3.new,CFrame.new,Color3.fromRGB local PL=game:GetService("Players")
local function MK(name,pos,shirt,pants,skin,hair,face)
 local d=Instance.new("HumanoidDescription")
 d.HeadColor=skin d.TorsoColor=shirt d.LeftArmColor=shirt d.RightArmColor=shirt d.LeftLegColor=pants d.RightLegColor=pants
 if hair then d.HairAccessory=hair end if face then d.Face=face end
 local ok,m=pcall(function() return PL:CreateHumanoidModelFromDescription(d,Enum.HumanoidRigType.R15) end)
 if not ok then d.HairAccessory="" m=PL:CreateHumanoidModelFromDescription(d,Enum.HumanoidRigType.R15) end
 m.Name=name local h=m:FindFirstChildOfClass("Humanoid") h.DisplayDistanceType=Enum.HumanoidDisplayDistanceType.None h.HealthDisplayType=Enum.HumanoidHealthDisplayType.AlwaysOff
 for _,p in ipairs(m:GetDescendants()) do if p:IsA("BasePart") then p.Anchored=true p.CanCollide=false end end
 m.Parent=Cast
 local hrp=m.HumanoidRootPart local feet=hrp.CFrame*C(0,-hrp.Size.Y/2-h.HipHeight,0)
 m.PrimaryPart=nil m.WorldPivot=CFrame.new(feet.Position)
 m:PivotTo(C(pos)*CFrame.Angles(0,math.pi,0))
 m.WorldPivot=C(pos)*CFrame.Angles(0,math.pi,0)
 return m
end
local S,S2,S3=RGB(255,214,170),RGB(200,140,100),RGB(140,90,60)
MK("Teacher",V(-100,1.6,8),RGB(200,70,70),RGB(50,50,80),S,"63690008")
MK("Dentist",V(-50,1.6,8),RGB(240,240,250),RGB(60,60,80),S2,"376548738")
MK("Mom",V(0,1.6,8),RGB(240,120,170),RGB(60,90,160),RGB(250,200,160),"451220849")
MK("Me",V(5,1.6,8),RGB(250,200,40),RGB(40,80,200),S2,"376548738")
MK("Friend",V(50,1.6,8),RGB(90,200,120),RGB(50,50,60),S3,"63690008")
MK("Me2",V(56,1.6,8),RGB(250,200,40),RGB(40,80,200),S2,"451220849")
MK("Mayor",V(100,4.6,8),RGB(35,35,50),RGB(35,35,50),S,"376548738")
local cols={RGB(235,110,100),RGB(250,205,100),RGB(120,170,235),RGB(190,130,220)}
for i,x in ipairs({-130,-124,-118,-112}) do MK("Crowd"..i,V(x,1.6,8),cols[i],RGB(50,50,70),({S,S2,S3,S})[i],({"63690008","451220849","376548738","63690008"})[i]) end
_G.ORIG={} for _,m in ipairs(Cast:GetChildren()) do _G.ORIG[m.Name]=m:GetPivot() end
print("CAST OK")
