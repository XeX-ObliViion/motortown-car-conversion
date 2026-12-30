-- MTAdminServer: server-side half of the F8 menu's Admin tab (time and weather on a dedicated server).
-- The menu sends ServerCommand("mta <what> [arg]"); this hook runs on the server, checks that the sender is an
-- admin (PlayerState.bIsAdmin) and runs the game's own cheat on the server, which replicates to every player.
local VERSION = "0.4.0-wash1"
local function log(fmt, ...) print(string.format("[MTAdminServer] " .. fmt .. "\n", ...)) end

local function find_pc(name)
    for _, p in ipairs(FindAllOf("MotorTownPlayerController") or {}) do
        local n = ""
        pcall(function() n = p.PlayerState:GetPlayerName():ToString() end)
        if n == name then return p end
    end
end

-- job payout multipliers per level type (0 Driver .. 6 Police), set by an admin from the F8 menu
local payout = { [0] = 1, 1, 1, 1, 1, 1, 1, 0, 1 }   -- 7 = long taxi ride pay threshold ($), 8 = its multiplier

local active_admin_wash
local function wash_valid(obj) return obj ~= nil and obj:IsValid() end
local function wash_reply(pc, text)
    log("wash: %s", text)
    if not wash_valid(pc) then return end
    if not pcall(function() pc:ClientShowSystemMessage(FText(text)) end) then
        pcall(function() pc:ClientShowSystemMessage(text) end)
    end
end
local function handle_admin_wash(pc)
    -- The sender comes exclusively from the server's existing controller hook. No client-supplied target or settings.
    local ok_auth, authorized = pcall(function()
        return wash_valid(pc) and pc:HasAuthority() and wash_valid(pc.PlayerState) and pc.PlayerState.bIsAdmin == true
    end)
    if not (ok_auth and authorized) then log("wash refused: caller is not an authorized admin"); return end
    if wash_valid(active_admin_wash) then wash_reply(pc, "A wash is already running. Try again in a moment."); return end
    local vehicle, at, world, world_id
    local ok_target, reason = pcall(function()
        local cls = StaticFindObject("/Script/MotorTown.MTVehicle")
        vehicle = pc.Pawn
        if not (wash_valid(vehicle) and wash_valid(cls) and vehicle:IsA(cls) and vehicle:HasAuthority()) then
            return "Get in the driver's seat of your own car first."
        end
        local owner = vehicle.Net_OwnerPlayerState
        if not (wash_valid(owner) and owner:GetAddress() == pc.PlayerState:GetAddress()) then
            return "Wash Car can only wash the car you own and are driving."
        end
        world = pc:GetWorld()
        if not wash_valid(world) then return "Could not verify the game world." end
        world_id = world:GetAddress()
        local vw = vehicle:GetWorld()
        if not (wash_valid(vw) and vw:GetAddress() == world_id) then return "Could not verify your car's world." end
        local speed = vehicle:GetVelocity()
        if speed.X^2 + speed.Y^2 + speed.Z^2 > 50^2 then return "Park before washing." end
        at = vehicle:K2_GetActorLocation()
        local cars = FindAllOf("MTVehicle")
        if not cars then return "Could not check nearby vehicles." end
        local own = vehicle:GetAddress()
        for _, other in ipairs(cars) do
            if wash_valid(other) and other:GetAddress() ~= own then
                local ow = other:GetWorld()
                if wash_valid(ow) and ow:GetAddress() == world_id then
                    local p = other:K2_GetActorLocation()
                    if (p.X-at.X)^2 + (p.Y-at.Y)^2 + (p.Z-at.Z)^2 < 1400^2 then
                        return "Move clear of other vehicles before washing."
                    end
                end
            end
        end
    end)
    if not ok_target then wash_reply(pc,"Could not check your wash location."); return end
    if reason then wash_reply(pc,reason); return end
    if not at then wash_reply(pc,"Could not locate your car."); return end

    local volume
    local ok, err = pcall(function()
        local cls = StaticFindObject("/Script/MotorTown.MTVehicleDirtWashVolume")
        if not wash_valid(cls) then error("native wash volume unavailable") end
        volume = world:SpawnActor(cls, {X=at.X,Y=at.Y,Z=at.Z}, {Pitch=0,Yaw=0,Roll=0})
        if not wash_valid(volume) then error("native wash volume did not spawn") end
        volume:SetLifeSpan(3.0)
        local box = volume.WashArea
        if not wash_valid(box) then error("native wash box missing") end
        box.WashRatePerSecond = 1.0
        box.bWheelWashOnly = false
        box:SetBoxExtent({X=350.0,Y=350.0,Z=200.0}, true)
    end)
    if not ok then
        if wash_valid(volume) then pcall(function() volume:K2_DestroyActor() end) end
        log("native wash setup failed: %s", tostring(err))
        wash_reply(pc,"Could not start the wash.") 
        return
    end
    active_admin_wash = volume
    wash_reply(pc,"Washing your car. Stay parked for three seconds.")
end

-- Game 0.7.21 rejects a spawn unless two lists are full length: LevelRequirementsToDrive (7) and ToggleFunctions (9).
-- UE4SS drops arrays inside nested tables, so fill them in the call itself; the game's own spawns are never empty.
local spawn_hooked = false
local function hook_spawn()
    if spawn_hooked then return end
    RegisterHook("/Script/MotorTown.MotorTownPlayerController:ServerSpawnVehicle", function(_, sp)
        local ok, err = pcall(function()
            local s = sp:get()
            local levels, toggles = s.OwnerSetting.LevelRequirementsToDrive, s.VehicleColdState.ToggleFunctions
            if #levels == 0 then for i = 1, 7 do levels[i] = 0 end end
            if #toggles == 0 then for i = 1, 9 do toggles[i] = false end end
        end)
        if not ok then log("spawn lists: %s", tostring(err)) end
    end)
    spawn_hooked = true
end

local function handle(pc, cmd)
    if cmd == "mta wash_car" then return handle_admin_wash(pc) end
    local mode, amount, target = cmd:match("^mta%s+money%s+(%S+)%s+(%-?%d+)%s+(.+)$")
    if mode then
        local admin = false
        pcall(function() admin = pc.PlayerState.bIsAdmin end)
        if not admin then log("refused %s (not admin)", cmd); return end
        local t = find_pc(target)
        if not t then log("money: player %s not found", target); return end
        local ok, err = pcall(function()
            if mode == "set" then t:ServerSetMoney(tonumber(amount))
            else t:ClientAddMoney(tonumber(amount), "Admin", FText("Admin"), true, "", "") end
        end)
        log("money %s %s for %s: %s", mode, amount, target, ok and "ok" or tostring(err))
        return
    end
    -- spawn on the server itself (0.7.20: a client's ServerSpawnVehicle is dropped without a reason): the F8 menu sends
    -- the vehicle key, the absolute world location and the yaw; the result is checked 2.5 s later and logged
    local key, x, y, z, yaw = cmd:match("^mta%s+spawn%s+(%S+)%s+(%-?[%d%.]+)%s+(%-?[%d%.]+)%s+(%-?[%d%.]+)%s+(%-?[%d%.]+)$")
    if key then
        local admin, who = false, "?"
        pcall(function() admin = pc.PlayerState.bIsAdmin end)
        pcall(function() who = pc.PlayerState:GetPlayerName():ToString() end)
        if not admin then log("refused spawn %s from %s (not admin)", key, who); return end
        local at = { X = tonumber(x), Y = tonumber(y), Z = tonumber(z) }
        local before = {}
        for _, v in ipairs(FindAllOf("MTVehicle") or {}) do pcall(function() before[v:GetAddress()] = true end) end
        local ok, err = pcall(function()
            hook_spawn()
            pc:ServerSpawnVehicle({ VehicleKey = FName(key), AbsoluteLocation = at,
                Rotation = { Pitch = 0, Yaw = tonumber(yaw), Roll = 0 },
                bResetOnSpawn = true, bResetIfCollide = true, bForceSimulate = true })
        end)
        log("spawn %s for %s at (%.0f, %.0f, %.0f): call %s", key, who, at.X, at.Y, at.Z, ok and "ok" or tostring(err))
        ExecuteWithDelay(2500, function()
            ExecuteInGameThread(function()
                local new = {}
                for _, v in ipairs(FindAllOf("MTVehicle") or {}) do
                    local fresh = false
                    pcall(function() fresh = not before[v:GetAddress()] end)
                    if fresh then pcall(function() new[#new + 1] = v:GetFullName():match("([%w_]+)_C") or v:GetFullName() end) end
                end
                log("spawn %s result: %d new vehicle(s) %s", key, #new, table.concat(new, ", "))
            end)
        end)
        return
    end
    local list = cmd:match("^mta%s+payout%s+([%d%.,]+)$")
    if list then
        local admin = false
        pcall(function() admin = pc.PlayerState.bIsAdmin end)
        if not admin then log("refused %s (not admin)", cmd); return end
        local i = 0
        for v in list:gmatch("[^,]+") do if i <= 8 then payout[i] = tonumber(v) or payout[i] end; i = i + 1 end
        log("payouts now %s", list)
        return
    end
    local what, arg = cmd:match("^mta%s+(%S+)%s*(%S*)")
    if not what then return end
    local admin = false
    pcall(function() admin = pc.PlayerState.bIsAdmin end)
    local who = "?"
    pcall(function() who = pc.PlayerState:GetPlayerName():ToString() end)
    if not admin then log("refused %s from %s (not admin)", cmd, who); return end
    local ok, err = pcall(function()
        if what == "time" then pc:Cheat_TimeOfDay(tonumber(arg) or 12)
        elseif what == "timespeed" then pc:Cheat_TimeOfDaySpeed(tonumber(arg) or 1)
        elseif what == "sunny" then pc:Cheat_Sunny()
        elseif what == "rain" then pc:Cheat_Rain()
        else error("unknown command") end
    end)
    log("%s %s from %s: %s", what, arg, who, ok and "ok" or tostring(err))
end

-- the controller class isn't loaded yet when mods start: retry until the hook registers
local function try_hook()
    local f = StaticFindObject("/Script/MotorTown.MotorTownPlayerController:ServerCommand")
    if not (f and f:IsValid()) then return false end
    local ok, err = pcall(function()
        RegisterHook("/Script/MotorTown.MotorTownPlayerController:ServerCommand", function(ctx, command)
            local pc, cmd = ctx:get(), ""
            pcall(function() cmd = command:get():ToString() end)
            if cmd:sub(1, 4) == "mta " then
                ExecuteInGameThread(function() pcall(handle, pc, cmd) end)
            end
        end)
    end)
    log("hook %s", ok and "registered" or ("failed: " .. tostring(err)))
    return true
end
-- every job payment goes out through ClientAddMoneyAndExp on the earning player's controller: top it up there
local function try_payout_hook()
    local f = StaticFindObject("/Script/MotorTown.MotorTownPlayerController:ClientAddMoneyAndExp")
    if not (f and f:IsValid()) then return false end
    pcall(function()
        RegisterHook("/Script/MotorTown.MotorTownPlayerController:ClientAddMoneyAndExp", function(ctx, context, money, level)
            local pc = ctx:get()
            local m, lt = 0, 0
            pcall(function() m = money:get() end)
            pcall(function() lt = level:get() end)
            local mult = payout[lt] or 1
            if lt == 1 and payout[7] > 0 and (tonumber(m) or 0) >= payout[7] then mult = payout[8] end
            if mult == 1 or (tonumber(m) or 0) <= 0 then return end
            local extra = math.floor(m * (mult - 1))
            ExecuteInGameThread(function()
                pcall(function() pc:ClientAddMoney(extra, "Payout bonus", FText("Job payout bonus"), true, "", "") end)
            end)
        end)
    end)
    log("payout hook registered")
    return true
end
log("v%s loaded", VERSION)
LoopAsync(2000, function() return try_payout_hook() end)
LoopAsync(2000, function() return try_hook() end)
