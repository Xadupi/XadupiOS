-- XadupiOS — configuration Hyprland (format Lua, Hyprland >= 0.57)
local terminal = "kitty"
local files    = "dolphin"
local menu     = "wofi --show drun"
local mod      = "SUPER"

hl.monitor({ output = "", mode = "preferred", position = "auto", scale = 1 })

hl.env("XCURSOR_SIZE", "24")
hl.env("QT_QPA_PLATFORMTHEME", "kde")
hl.env("QT_STYLE_OVERRIDE", "kvantum")

hl.on("hyprland.start", function()
    hl.exec_cmd("dbus-update-activation-environment --systemd WAYLAND_DISPLAY XDG_CURRENT_DESKTOP")
    hl.exec_cmd("/usr/local/bin/xadupi-hypr-wallpaper")
    hl.exec_cmd("waybar")
    hl.exec_cmd("waybar -c ~/.config/waybar/clock.jsonc -s ~/.config/waybar/clock.css")  -- horloge de bureau
    hl.exec_cmd("waybar -c ~/.config/waybar/monitor.jsonc -s ~/.config/waybar/monitor.css")  -- moniteur de ressources
    hl.exec_cmd("mako")
    hl.exec_cmd("hypridle")
    hl.exec_cmd("nm-applet --indicator")
    hl.exec_cmd("/usr/lib/polkit-kde-authentication-agent-1")
end)

hl.config({
    general = {
        gaps_in = 4, gaps_out = 10, border_size = 2,
        col = { active_border = "rgb(ffb000)", inactive_border = "rgb(3a2a00)" },
        layout = "dwindle", resize_on_border = true,
    },
    decoration = {
        rounding = 6, inactive_opacity = 0.92,
        blur = { enabled = true, size = 6, passes = 2 },
        shadow = { enabled = true, range = 12, color = "rgba(ffb00022)" },
    },
    animations = { enabled = true },
    dwindle = { preserve_split = true },
    misc = {
        force_default_wallpaper = 0,
        disable_hyprland_logo = true,
        disable_splash_rendering = true,
        background_color = "rgb(0a0a0a)",
    },
    input = {
        kb_layout = "fr", numlock_by_default = true, follow_mouse = 1,
        touchpad = { natural_scroll = true, tap_to_click = true },
    },
})

hl.curve("crt", { type = "bezier", points = { {0.2, 0.9}, {0.1, 1.0} } })
hl.animation({ leaf = "windows",    enabled = true, speed = 4, bezier = "crt", style = "popin 85%" })
hl.animation({ leaf = "fade",       enabled = true, speed = 4, bezier = "crt" })
hl.animation({ leaf = "workspaces", enabled = true, speed = 4, bezier = "crt", style = "slide" })

local x = hl.dsp.exec_cmd
hl.bind("CTRL + ALT + T", x(terminal))
hl.bind(mod .. " + Return", x(terminal))
hl.bind(mod .. " + E", x(files))
hl.bind(mod .. " + D", x(menu))
hl.bind(mod .. " + Space", x(menu))
hl.bind(mod .. " + Q", hl.dsp.window.close())
hl.bind(mod .. " + F", hl.dsp.window.fullscreen())
hl.bind(mod .. " + V", hl.dsp.window.float({ action = "toggle" }))
hl.bind(mod .. " + L", x("pidof hyprlock || hyprlock"))
hl.bind(mod .. " + SHIFT + M", x("hyprctl dispatch 'hl.dsp.exit()'"))
hl.bind("Print", x([[grim -g "$(slurp)" - | wl-copy]]))

for _, d in ipairs({ "left", "right", "up", "down" }) do
    hl.bind(mod .. " + " .. d, hl.dsp.focus({ direction = d }))
end
local ws = { "ampersand", "eacute", "quotedbl", "apostrophe", "parenleft" }
for i, k in ipairs(ws) do
    hl.bind(mod .. " + " .. k,         hl.dsp.focus({ workspace = i }))
    hl.bind(mod .. " + SHIFT + " .. k, hl.dsp.window.move({ workspace = i }))
end
hl.bind(mod .. " + mouse:272", hl.dsp.window.drag(),   { mouse = true })
hl.bind(mod .. " + mouse:273", hl.dsp.window.resize(), { mouse = true })

local r = { locked = true, repeating = true }
hl.bind("XF86AudioRaiseVolume", x("wpctl set-volume -l 1 @DEFAULT_AUDIO_SINK@ 5%+"), r)
hl.bind("XF86AudioLowerVolume", x("wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-"), r)
hl.bind("XF86AudioMute",        x("wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle"), { locked = true })
hl.bind("XF86MonBrightnessUp",   x("brightnessctl set 5%+"), r)
hl.bind("XF86MonBrightnessDown", x("brightnessctl set 5%-"), r)
hl.bind("XF86AudioPlay", x("playerctl play-pause"), { locked = true })
