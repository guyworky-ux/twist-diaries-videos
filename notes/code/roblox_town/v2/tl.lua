game.Selection:Set({}) local V,C=Vector3.new,CFrame.new local cam=workspace.CurrentCamera cam.CameraType=Enum.CameraType.Scriptable cam.FieldOfView=48
local Cast,S=workspace.Cast,workspace.Set local R=CFrame.Angles(0,0,math.rad(90))
local function M(n) return Cast[n] end
for n,o in pairs(_G.ORIG2) do M(n):ScaleTo(1) M(n):PivotTo(o[1]) M(n):ScaleTo(o[2]) end
local Ham=S.Hamster Ham:PivotTo(C(-16,0,-17)) S.GiftLid.CFrame=C(-9.7,1.8,4.0) S.GiftBox.CFrame=C(-9.7,0.8,4.0)
M("Friend"):PivotTo(C(-8,0,5.2)) M("Me"):PivotTo(C(-5.5,0,7)) M("Teacher"):PivotTo(C(2.5,0,8.6)) M("Mom"):PivotTo(C(-25,0,22)) M("Baby"):PivotTo(C(-28,0,22))
local ids={idle=507766388,walk=507777826,cheer=507770677,laugh=507770818,wave=507770239,point=507770453,dance=507771019}
local function play(n,a,sp) local an=M(n).Humanoid:FindFirstChildOfClass("Animator") for _,tr in ipairs(an:GetPlayingAnimationTracks()) do tr:Stop(0.2) end local A=Instance.new("Animation") A.AnimationId="rbxassetid://"..ids[a] local tr=an:LoadAnimation(A) tr.Looped=true tr:Play(0.2) if sp then tr:AdjustSpeed(sp) end end
for _,n in ipairs({"Neighbor","Me","Friend","Teacher","Mom","Baby"}) do play(n,"idle") end
local em=S.Poof.ParticleEmitter
local function poof(p,n) S.Poof.Position=p em:Emit(n or 24) end
local function shrink(n,to,d) task.spawn(function() local m=M(n) local s0=m:GetScale() d=d or 0.5 poof(m:GetPivot().Position+V(0,2*s0,0),26) local st=os.clock() while true do local x=math.min(1,(os.clock()-st)/d) local c1=1.9 local e=1+(c1+1)*(x-1)^3+c1*(x-1)^2 local s=s0+(to-s0)*e m:ScaleTo(math.max(to*0.8,s)) if x>=1 then break end task.wait() end m:ScaleTo(to) end) end
local function lk(p,l,t) local j=CFrame.Angles(math.rad(0.35*math.sin(t*1.3)),math.rad(0.35*math.sin(t*0.9+1)),0) return CFrame.lookAt(p,l)*j*R end
local function L(a,b,x) return a+(b-a)*x end
local function E(x) x=math.clamp(x,0,1) return x*x*(3-2*x) end
local ev={
 {0.05,function() play("Neighbor","wave") end},
 {1.5,function() shrink("Neighbor",0.12,0.45) end},
 {1.9,function() play("Me","walk",0.9) end},
 {3.35,function() play("Me","idle") end},
 {4.35,function() play("Friend","idle") M("Me"):PivotTo(C(-22,0,22)) end},
 {5.15,function() task.spawn(function() local st=os.clock() while os.clock()-st<0.5 do local x=(os.clock()-st)/0.5 S.GiftLid.CFrame=C(-9.7,1.8+x*2.2,4.0)*CFrame.Angles(x*1.2,0,x*0.6) task.wait() end end) end},
 {5.95,function() play("Friend","cheer",1.2) end},
 {7.1,function() shrink("Friend",0.12,0.45) end},
 {7.45,function() M("Friend"):PivotTo(C(-16,2.15,-17)*CFrame.Angles(0,-math.pi/2,0)) play("Friend","cheer",1.4) end},
 {8.35,function() play("Teacher","point") end},
 {10.7,function() shrink("Teacher",0.08,0.45) end},
 {11.05,function() M("Teacher"):PivotTo(C(5.3,3.25,12.2)) play("Teacher","wave",1.3) end},
 {12.0,function() M("Me"):PivotTo(C(0.2,0,4)*CFrame.Angles(0,-math.pi/2,0)) M("Mom"):PivotTo(C(1.5,0,4)*CFrame.Angles(0,math.pi/2,0)) M("Baby"):PivotTo(C(3.3,0,4.3)) play("Mom","idle") end},
 {13.25,function() M("Mom"):PivotTo(C(1.6,0,4)) M("Me"):PivotTo(C(0.2,0,4.3)) play("Mom","point",0.8) end},
 {15.38,function() shrink("Mom",0.09,0.5) end},
 {16.0,function() play("Baby","laugh") play("Me","idle") end},
 {17.6,function() play("Baby","dance") end},
}
local bl=S.Blk local t0 local ei=1 local last=os.clock()
local function shotAt(t)
 if t<1.9 then local x=E(t/1.9) return lk(V(L(-29,-29.6,x),L(1.6,1.9,x),L(-18.5,-16.5,x)),V(-30,L(3,2.2,x),-11),t)
 elseif t<4.35 then local x=E((t-1.9)/2.45) local mp=M("Me"):GetPivot().Position return lk(V(L(-3,-5.2,x),L(9,4.6,x),L(-10,-1.5,x)),mp+V(0,L(2.5,3.6,x),0),t)
 elseif t<7.45 then local x=E((t-4.35)/2.7) return lk(V(L(-6.6,-7.9,x),L(5.0,4.5,x),L(-5,-2.8,x)),V(-8.5,L(3.5,3.3,x),5),t)
 elseif t<8.35 then local hx=-16+(t-7.45)*6 return lk(V(hx-0.5,1.6,-23),V(hx,1.9,-17),t)
 elseif t<10.7 then local x=E((t-8.35)/2.35) return lk(V(L(4.2,3,x),L(4.6,4.5,x),L(1.5,3.4,x)),V(2.5,3.9,8.6),t)
 elseif t<11.05 then return lk(V(3,4.5,3.4),V(2.5,L(3.9,1.2,E((t-10.7)/0.35)),8.6),t)
 elseif t<12.0 then local x=E((t-11.05)/0.9) return lk(V(L(5.6,5.9,x),L(4.6,4.1,x),L(7.5,9.2,x)),V(6,3.9,12),t)
 elseif t<15.38 then local x=E((t-12.0)/3.38) local a=L(-0.35,0.25,x) return lk(V(1.6+math.sin(a)*7.5,4.3,4-math.cos(a)*7.5),V(1.9,3.3,4),t)
 else local x=E((t-15.38)/1.2) local x2=E((t-17.2)/2.5) return lk(V(L(2.9,3.6,x2),L(2.2,1.1,x),L(-2,0.9,x2)),V(L(2.2,3.6,x2),L(2.2,1.05,x),4),t) end
end
-- start
cam.CFrame=shotAt(0) bl.CFrame=cam.CFrame*C(0,0,-1) local w=os.clock() while os.clock()-w<1.5 do task.wait() end bl.CFrame=C(0,-60,0)
t0=os.clock() last=t0
while true do
 local now=os.clock() local t=now-t0 local dt=now-last last=now
 while ev[ei] and t>=ev[ei][1] do ev[ei][2]() ei=ei+1 end
 if t<3.35 and t>=1.9 then local x=(t-1.9)/1.45 M("Me"):PivotTo(C(-5.5,0,L(7,2.2,x))) end
 if t>=7.45 and t<8.35 then local hx=-16+(t-7.45)*6 local b=0.18*math.abs(math.sin(t*16)) Ham:PivotTo(C(hx,b,-17)) M("Friend"):PivotTo(C(hx,2.15+b,-17)*CFrame.Angles(0,-math.pi/2,0)) end
 for _,m in ipairs(Cast:GetChildren()) do local h=m:FindFirstChildOfClass("Humanoid") local an=h and h:FindFirstChildOfClass("Animator") if an then an:StepAnimations(dt) end end
 cam.CFrame=shotAt(t)
 if t>=20 then break end
 task.wait()
end
bl.CFrame=cam.CFrame*C(0,0,-1) print("TL DONE")
