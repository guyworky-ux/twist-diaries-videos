local V,CF=Vector3.new,CFrame.new local cam=workspace.CurrentCamera cam.CameraType=Enum.CameraType.Scriptable cam.FieldOfView=50
local Cst=workspace.Cast local T=workspace.Town local R=CFrame.Angles(0,0,math.rad(90))
for _,m in ipairs(Cst:GetChildren()) do m:ScaleTo(1) m:PivotTo(_G.ORIG[m.Name]) end
local hm=T.Hamster hm.Position=V(44,2.2,6) local bl=T.Blk
local function M(n) return Cst[n] end
local function X(n) return M(n):GetPivot().Position end
local function cf(c,d,yo) return CFrame.lookAt(c+V(0,yo or 0.6,-d),c)*R end
local function shot(c,d,yo) cam.CFrame=cf(c,d,yo) end
local t0 local function at(t) while os.clock()-t0<t do task.wait() end end
local function shrink(m,to,d) d=d or 0.45 local s=os.clock() while true do local x=math.min(1,(os.clock()-s)/d) local e=x*x*(3-2*x) m:ScaleTo(1+(to-1)*e) if x>=1 then break end task.wait() end end
local function glide(a,b,d) local s=os.clock() while true do local x=math.min(1,(os.clock()-s)/d) local e=x*x*(3-2*x) cam.CFrame=a:Lerp(b,e) if x>=1 then break end task.wait() end end
local Y=4.2
shot(V(-121,Y,8),9) bl.CFrame=cam.CFrame*CF(0,0,-1) task.wait(1.5) bl.CFrame=CF(0,-50,0)
t0=os.clock()
task.delay(1.75,function() shrink(M("Crowd3"),0.15) end)
at(2.7) shot(V(-97.5,Y,8),9)
at(4.2) shrink(M("Teacher"),0.45)
at(4.7) glide(cf(V(-97.5,Y,8),9),cf(V(-96.6,3,8),5.5),0.6)
at(5.6) shot(V(-48,Y,8),7.5)
at(7.1) shrink(M("Dentist"),0.08)
at(7.6) M("Dentist"):PivotTo(CF(-46.9,1.6,8)) shot(V(-46.5,2.7,8),3.2,0.2)
at(8.6) shot(V(2.5,Y,8),9)
at(10.15) shrink(M("Mom"),0.12)
at(10.5) do local p=X("Me") M("Mom"):PivotTo(CF(p.X-0.5,4.0,7.38)) T.Pocket.Position=V(p.X-0.5,4.25,7.44) shot(V(p.X-0.3,4.3,8),2.6,0.1) end
at(11.45) shot(V(53,Y,8),9)
at(13.45) shrink(M("Friend"),0.15)
at(14.0) do local s=os.clock() while os.clock()-t0<15.15 do local x=(os.clock()-s) local hx=47+x*3 local b=0.15*math.abs(math.sin(x*14)) hm.Position=V(hx,2.2+b,6) M("Friend"):PivotTo(CF(hx,3.3+b,6)*CFrame.Angles(0,math.pi*0.5,0)) shot(V(hx,2.9,6),4.2,0.3) task.wait() end end
shot(V(100,6.5,8),8)
at(17.15) shrink(M("Mayor"),0.06)
at(17.6) M("Mayor"):PivotTo(CF(112,6,6)) glide(cf(V(100,6.5,8),8),cf(V(112,6.4,6),2.8,0.2),0.6)
at(18.6) for i=1,4 do M("Crowd"..i):ScaleTo(0.15) M("Crowd"..i):PivotTo(CF(-122.6+i*0.9,1.6,8)) end shot(V(-120.4,2.1,8),3.2,0.2)
at(20.3) M("Mom"):PivotTo(CF(-10,-50,0)) shot(V(X("Me").X,Y,8),7)
at(22.05) shrink(M("Me"),0.1,0.5)
at(22.6) do local p=X("Me") glide(cf(V(p.X,Y,8),7),cf(V(p.X,2.0,8),2.6,0.15),0.6) end
at(25.6) bl.CFrame=cam.CFrame*CF(0,0,-1) print("ANIM2 DONE")
