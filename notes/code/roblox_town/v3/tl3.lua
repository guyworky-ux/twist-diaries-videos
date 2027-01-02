game.Selection:Set({}) local V,C=Vector3.new,CFrame.new local cam=workspace.CurrentCamera cam.CameraType=Enum.CameraType.Scriptable cam.FieldOfView=48
local Cast,S=workspace.Cast,workspace.Set local R=CFrame.Angles(0,0,math.rad(90)) local PI=math.pi
local function M(n) return Cast[n] end
for n,o in pairs(_G.ORIG3) do M(n):ScaleTo(1) M(n):PivotTo(o[1]) M(n):ScaleTo(o[2]) end
local D=_G.DESK
local function seat(n,k) local p=D[k] M(n):PivotTo(C(p.X,-0.25,p.Z+1.9)) end
local function face(n,pos,target) M(n):PivotTo(CFrame.lookAt(pos,V(target.X,pos.Y,target.Z))) end
game.Lighting.ExposureCompensation=0 M("Leo"):ScaleTo(0.35) M("Leo"):PivotTo(C(D["21"].X,2.85,D["21"].Z))
seat("Mia","31") seat("Kid1","12") seat("Kid2","22") seat("Kid3","32") seat("Kid4","13") seat("Kid5","23")
S.Note.CFrame=C(D["21"].X+0.9,2.88,D["21"].Z+0.3)
local ph=S.Phone local hand=M("Phone").RightHand
local ids={idle=507766388,walk=507777826,cheer=507770677,laugh=507770818,wave=507770239,point=507770453,dance=507771019,sit=2506281703}
local function play(n,a,sp) local an=M(n).Humanoid:FindFirstChildOfClass("Animator") for _,tr in ipairs(an:GetPlayingAnimationTracks()) do tr:Stop(0.25) end local A=Instance.new("Animation") A.AnimationId="rbxassetid://"..ids[a] local tr=an:LoadAnimation(A) tr.Looped=true tr:Play(0.25) if sp then tr:AdjustSpeed(sp) end end
for _,n in ipairs({"Phone","Girl","Grandma","Leo"}) do play(n,"idle") end
for _,n in ipairs({"Mia","Kid1","Kid2","Kid3","Kid4","Kid5"}) do play(n,"sit") end
local em=S.Poof.ParticleEmitter local sk=S.Spark.ParticleEmitter
local function shrink(n,to,d,spark) task.spawn(function() local m=M(n) local s0=m:GetScale() d=d or 0.5 local pp=m:GetPivot().Position+V(0,2*s0,0) if spark then S.Spark.Position=pp sk:Emit(60) else S.Poof.Position=pp em:Emit(26) end local st=os.clock() while true do local x=math.min(1,(os.clock()-st)/d) local c1=1.6 local e=1+(c1+1)*(x-1)^3+c1*(x-1)^2 local s=s0+(to-s0)*e m:ScaleTo(math.max(math.min(s0,to)*0.8,s)) if x>=1 then break end task.wait() end m:ScaleTo(to) end) end
local function lk(p,l,t) local j=CFrame.Angles(math.rad(0.3*math.sin(t*1.3)),math.rad(0.3*math.sin(t*0.9+1)),0) return CFrame.lookAt(p,l)*j*R end
local function L(a,b,x) return a+(b-a)*x end local function E(x) x=math.clamp(x,0,1) return x*x*(3-2*x) end
local O=V(120,0,0)
local ev={
 {0.0,function() play("Phone","wave",0.8) end},
 {3.3,function() shrink("Phone",0.12,0.45) end},
 {3.95,function() play("Girl","point",0.9) end},
 {5.0,function() shrink("Girl",0.12,0.45) play("Grandma","laugh") end},
 {5.8,function() game.Lighting.ExposureCompensation=-0.9 end},
 {8.4,function() M("Leo"):ScaleTo(1) M("Leo"):PivotTo(C(120,0,-14)*CFrame.Angles(0,PI,0)) play("Leo","point") for i=1,5 do play("Kid"..i,"sit") end end},
 {9.7,function() shrink("Leo",0.35,0.5) end},
 {10.6,function() M("Leo"):ScaleTo(0.35) M("Leo"):PivotTo(C(D["21"].X,2.85,D["21"].Z)) play("Leo","idle",0.7) end},
 {11.0,function() local lp=V(120,0,-4) local sp={V(116.5,0,-3),V(123.5,0,-3),V(117,0,0.5),V(123,0,0.5),V(120,0,0.8)} for i=1,5 do face("Kid"..i,sp[i],lp) play("Kid"..i,i%2==0 and "laugh" or "point") end end},
 {12.15,function() seat("Kid1","12") seat("Kid2","22") seat("Kid3","32") seat("Kid4","13") seat("Kid5","23") for i=1,5 do play("Kid"..i,"sit") end end},
 {17.6,function() task.spawn(function() local st=os.clock() local a=S.Note.Position local b=V(D["31"].X-0.9,2.88,D["31"].Z+0.3) while os.clock()-st<1.0 do local x=E((os.clock()-st)/1.0) S.Note.CFrame=C(a:Lerp(b,x))*CFrame.Angles(0,x*0.6,0) task.wait() end end) end},
 {22.3,function() play("Leo","wave",0.6) end},
 {23.9,function() play("Leo","idle",0.6) end},
 {27.0,function() shrink("Leo",1.0,0.8,true) play("Leo","cheer",0.8) end},
 {28.2,function() play("Leo","idle") end},
 {31.6,function() local sp={V(113,0,1),V(113,0,7),V(120,0,7),V(127,0,7),V(127,0,1.5)} local lp=V(120,0,-4) for i=1,5 do face("Kid"..i,sp[i],lp) play("Kid"..i,"cheer",1.1) end end},
}
local function shotAt(t)
 if t<2.3 then local x=E(t/2.3) return lk(V(0,L(15,8,x),L(-30,-17,x)),V(0,L(10,9,x),26),t)
 elseif t<3.9 then local x=E((t-2.3)/1.6) return lk(V(L(-28.8,-29.3,x),L(3.2,2.6,x),L(-17.2,-15.8,x)),V(-30,L(3.1,2,x),-11),t)
 elseif t<5.8 then local x=E((t-3.9)/1.9) return lk(V(L(0.6,0.3,x),L(4.4,3.6,x),L(1.2,2.6,x)),V(0.4,L(3.6,2.4,x),8.7),t)
 elseif t<8.4 then local x=E((t-5.8)/2.6) return lk(V(L(112,119.4,x),L(9.5,4.3,x),L(-15,-8.6,x)),V(L(121,120,x),L(2.5,3.3,x),-4),t)
 elseif t<10.6 then local x=E((t-8.4)/2.2) return lk(V(120,L(5,4.6,x),L(-6,-8,x)),V(120,L(4.2,3,x),-14),t)
 elseif t<12.15 then local x=E((t-10.6)/1.55) return lk(V(L(120.4,119.6,x),L(6.2,5.4,x),L(-11.5,-10,x)),V(120,3.4,-3.5),t)
 elseif t<13.3 then return lk(V(120.2,3.55,-5.7),V(120,3.35,-4),t)
 elseif t<17.4 then local x=E((t-13.3)/4.1) return lk(V(L(125.4,125.9,x),L(6.4,5.6,x),L(-10,-8.6,x)),V(127,3.4,-2.1),t)
 elseif t<22.3 then local x=E((t-17.5)/1.3) local nx=L(120.9,126.1,x) local y=E((t-19.2)/3.1) return lk(V(nx-0.6+0.4*y,L(5.6,4.5,y),L(-7.6,-6.4,y)),V(nx+0.4*y,L(2.9,3.2,y),L(-3.7,-2.6,y)),t)
 elseif t<26.0 then local x=E((t-22.3)/3.7) return lk(V(L(120.9,120.3,x),L(3.2,3.35,x),L(-6.6,-6.1,x)),V(120,3.75,-4),t)
 elseif t<28.2 then local x=E((t-26.0)/2.2) return lk(V(L(120,120.5,x),L(3.3,2.8,x),L(-9.5,-12.5,x)),V(120,L(4,6.2,x),-4),t)
 elseif t<31.6 then local x=E((t-28.2)/3.4) return lk(V(L(126.6,126.9,x),L(4.2,4.1,x),L(-6.6,-5.2,x)),V(127,3.5,-2.1),t)
 else local x=E((t-31.6)/2.4) return lk(V(L(121,120,x),L(5,8,x),L(-11,-16.5,x)),V(121,L(4.5,3.8,x),-1),t) end
end
local bl=S.Blk local ei=1
cam.CFrame=shotAt(0) bl.CFrame=cam.CFrame*C(0,0,-1) local w=os.clock() while os.clock()-w<1.5 do task.wait() end bl.CFrame=C(0,-60,0)
local t0=os.clock() local last=t0
while true do
 local now=os.clock() local t=now-t0 local dt=now-last last=now
 while ev[ei] and t>=ev[ei][1] do ev[ei][2]() ei=ei+1 end
 if t<3.3 then ph.CFrame=hand.CFrame*C(0,-0.4,-0.3)*CFrame.Angles(math.rad(70),0,0) elseif t<3.4 then ph.CFrame=C(0,-40,0) end
 for _,m in ipairs(Cast:GetChildren()) do local h=m:FindFirstChildOfClass("Humanoid") local an=h and h:FindFirstChildOfClass("Animator") if an then an:StepAnimations(dt) end end
 cam.CFrame=shotAt(t)
 if t>=34 then break end
 task.wait()
end
bl.CFrame=cam.CFrame*C(0,0,-1) game.Lighting.ExposureCompensation=0 print("TL3 DONE")
