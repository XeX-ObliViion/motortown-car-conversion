-- Local idle test, never in a pack. Sit in a warm, parked car (solo), press Ctrl+Shift+F12, wait ~1 min.
-- Test 2: tries idle / friction / max-rpm settings, stops at the first stall, in memory only, logs [Idle test] lines to UE4SS.log, then restores the asset.
local STEP_MS, HOLD, SETTLE = 250, 32, 20   -- 8 s per setting, the last 3 s are measured
local TESTS = {{0.0004,600000,6400},{0.00025,600000,6400},{0.00025,600000,5200},{0.0004,1300000,6400},{0.0002,600000,6400},{0.0004,1800000,6400},{0.0004,2600000,6400},{0.00017,600000,6400}}   -- idle, friction, max rpm
local running = false
local function valid(x) local ok, g = pcall(function() return x and x:IsValid() end); return ok and g end
local function call(f) local ok, r = pcall(f); if ok then return r end end
local function log(s) print("[Idle test] " .. s .. "\n") end
local function local_car()
    local pcs = call(function() return FindAllOf("MotorTownPlayerController") end)
    local mine, n = nil, 0
    for _, c in ipairs(type(pcs) == "table" and pcs or {}) do
        if valid(c) and valid(call(function() return c:GetWorld() end)) then
            n = n + 1
            if call(function() return c:IsLocalController() and c:HasAuthority() end) then mine = c end
        end
    end
    if n ~= 1 or not mine then return end
    local v = call(function() return mine.Pawn end)
    local e = valid(v) and call(function() return v.EngineComponent end)
    if valid(e) then return v, e end
end
local function start()
    if running then return end
    local v, e = local_car()
    if not v then log("needs a solo game and you in the driver's seat"); return end
    local a = call(function() return e.EngineData end)
    if not valid(a) then log("no engine data"); return end
    local id = v:GetAddress()
    local p = a.EngineProperty
    local idle0, fric0, max0 = p.IdleThrottle, p.FrictionCoulombCoeff, p.MaxRPM
    local function set(i, f, m) local q = a.EngineProperty; q.IdleThrottle = i; q.FrictionCoulombCoeff = f; q.MaxRPM = m end
    log(("car=%s engine=%s idle=%.6f friction=%.0f torque=%.0f max=%.0f rpm=%s"):format(v:GetClass():GetFName():ToString(),
        a:GetFName():ToString(), idle0, fric0, p.MaxTorque, max0, tostring(call(function() return e:GetRPM() end))))
    running = true
    local i, k, lo, hi, sum, cnt = 0, HOLD, nil, nil, 0, 0
    local trace = {}
    local function tick()
        if not running then return end
        local v2, e2 = local_car()
        if not v2 or v2:GetAddress() ~= id or not valid(a) then
            if valid(a) then set(idle0, fric0, max0) end
            running = false; log("stopped early, settings restored"); return
        end
        if i > 0 then
            trace[#trace + 1] = ("%.0f"):format(call(function() return e2:GetRPM() end) or -1)
            if call(function() return e2:IsIgnitionOn() end) == false then
                set(idle0, fric0, max0); running = false
                log(("STALLED at idle=%.6f friction=%.0f max=%.0f rpm trace %s"):format(TESTS[i][1], TESTS[i][2], TESTS[i][3], table.concat(trace, " ")))
                log("done, settings restored"); return
            end
        end
        if i > 0 and k > SETTLE and k <= HOLD then
            local r = call(function() return e2:GetRPM() end) or -1
            lo = math.min(lo or r, r); hi = math.max(hi or r, r); sum = sum + r; cnt = cnt + 1
        end
        if k >= HOLD then
            if i > 0 then log(("idle=%.6f friction=%.0f max=%.0f -> rpm avg %.0f (%.0f-%.0f) throttle=%s ignition=%s"):format(TESTS[i][1], TESTS[i][2], TESTS[i][3],
                sum / cnt, lo, hi, tostring(call(function() return e2:GetThrottle() end)), tostring(call(function() return e2:IsIgnitionOn() end)))) log("  trace " .. table.concat(trace, " ")) end
            i = i + 1; k = 0; trace = {}; lo, hi, sum, cnt = nil, nil, 0, 0
            local t = TESTS[i]
            if t then set(t[1], t[2], t[3]) else set(idle0, fric0, max0) end
            if not t then running = false; log("done, settings restored"); return end
        end
        k = k + 1
    end
    LoopAsync(STEP_MS, function()
        if running then ExecuteInGameThread(function()
            local ok, err = pcall(tick)
            if not ok then running = false; log("error " .. tostring(err))
                pcall(set, idle0, fric0, max0) end
        end) end
        return not running
    end)
end
RegisterKeyBind(Key.F12, {ModifierKey.CONTROL, ModifierKey.SHIFT}, function() ExecuteInGameThread(function()
    local ok, err = pcall(start); if not ok then running = false; log("error " .. tostring(err)) end end) end)
log("ready (test 2): Ctrl+Shift+F12")
