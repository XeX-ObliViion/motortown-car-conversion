-- Evo GTR digital dash: reads the local player's own car and feeds the numbers to its screen. Display only.
local pc,mid,dash,car,prev
local tick,idleticks=0,0
local P={}
local function call(f) local ok,r=pcall(f); if ok then return r end end
local function valid(o) return o and call(function() return o:IsValid() end) end
local function log(s) print("[Evo GTR dash] "..s.."\n") end
local function clamp(x,lo,hi)
    if type(x)~="number" or x~=x then return lo end
    return math.max(lo,math.min(hi,x))
end
local function controller()
    if valid(pc) then return pc end
    for _,v in ipairs(call(function() return FindAllOf("MotorTownPlayerController") end) or {}) do
        if valid(v) and call(function() return v:IsLocalController() end) then pc=v; return v end
    end
end
-- game: 0 reverse, 1 neutral, 2 and up = first and up; screen: 11 R, 10 N, 12 a dash
local function glyph(g)
    if type(g)~="number" then return 12 end
    if g==0 then return 11 elseif g==1 then return 10 elseif g>=2 and g<=9 then return g-1 end
    return 12
end
local function update()
    tick=tick+1
    if not valid(pc) and tick%10~=1 then return end
    local c=controller(); if not c then return end
    local v=call(function() return c.Pawn end)
    if not valid(v) or call(function() return v:GetClass():GetFName():ToString() end)~="AC_EVOGTR_C" then car,mid,dash=nil,nil,nil; return end
    local a=call(function() return v:GetAddress() end); if not a then return end
    if a~=car then car,mid,dash=a,nil,nil end
    if not valid(dash) or not valid(mid) then
        if tick%10~=1 then return end
        dash=call(function() return v.Dashboard.DashboardMeshComponent end); if not valid(dash) then return end
        local i=call(function() return dash:GetMaterialIndex(FName("EvoDash")) end)
        if type(i)~="number" or i<0 then return end
        local m=call(function() return dash:GetMaterial(i) end); if not valid(m) then return end
        local n=call(function() return m:GetFullName() end) or ""
        if n:find("EvoGTRScreen",1,true) then mid=m
        else mid=call(function() return dash:CreateDynamicMaterialInstance(i,m,FName("EvoGTRScreen")) end) end
        if not valid(mid) then return end
        prev={}; log("display connected")
    end
    local e=call(function() return v.EngineComponent end); e=valid(e) and e or nil
    local rpm=e and call(function() return e:GetRPM() end)
    local on=e and call(function() return e:IsIgnitionOn() end)
    local g=call(function() return v.Transmission.CurrentGear end) or call(function() return v.TransmissionComponent.CurrentGear end)
        or call(function() return v.NetLC_TransmissionColdState.CurrentGear end)
    local s=call(function() return v:GetVelocity() end)
    local mph=s and type(s.X)=="number" and math.sqrt(s.X*s.X+s.Y*s.Y)*.0223693629 or 0
    local t=e and call(function() return e.NetLC_EngineHotState.CoolantTemp end)
    local now={MPH=math.floor(clamp(mph,0,399)+.5),EngineRPM=math.floor(clamp(rpm,0,9000)/20+.5)*20,Gear=glyph(g),
        Fuel=math.floor(clamp(call(function() return v:GetFuelRatio() end),0,1)*100+.5)/100,
        Coolant=math.floor(clamp(t,20,140)+.5),Ignition=on and 1 or 0}
    for k,x in pairs(now) do
        if prev[k]~=x then P[k]=P[k] or FName(k); mid:SetScalarParameterValue(P[k],x); prev[k]=x end
    end
    if on and not prev.logged then prev.logged=true; log(("on: rpm %s gear %s fuel %s water %s"):format(tostring(rpm),tostring(g),tostring(now.Fuel),tostring(t))) end
end
local busy,errors=false,0
LoopAsync(50,function()
    if busy then return false end
    busy=true
    ExecuteInGameThread(function()
        local ok,err=pcall(update)
        if not ok and errors<3 then errors=errors+1; log(tostring(err)) end
        busy=false
    end)
    return false
end)
log("loaded")
