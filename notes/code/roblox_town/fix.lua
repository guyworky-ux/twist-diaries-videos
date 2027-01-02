for _,m in ipairs(workspace.Cast:GetChildren()) do
 local head=m:FindFirstChild("Head")
 if head then
  if not head:FindFirstChildOfClass("Decal") then local d=Instance.new("Decal",head) d.Name="face" d.Texture="rbxasset://textures/face.png" d.Face=Enum.NormalId.Front end
  for _,acc in ipairs(m:GetChildren()) do if acc:IsA("Accessory") then
   local h=acc:FindFirstChild("Handle") local a=h and h:FindFirstChildOfClass("Attachment")
   local t=a and m:FindFirstChild(a.Name,true)
   if t and t~=a then for _,w in ipairs(h:GetChildren()) do if w:IsA("JointInstance") or w:IsA("WeldConstraint") then w:Destroy() end end h.CFrame=t.WorldCFrame*a.CFrame:Inverse() h.Anchored=true end
  end end
 end
end
print("FIX OK")
