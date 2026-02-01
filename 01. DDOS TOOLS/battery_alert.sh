#!/bin/bash

# Script to alert when battery is low or high.
# To be run periodically via cron or a systemd timer.

# --- Configuration ---
LOW_THRESHOLD=20
HIGH_THRESHOLD=80
# --- End Configuration ---

# --- Environment for Cron ---
# For cron jobs to be able to send desktop notifications, they need access to the user's session.
# These exports work on many systems. If they don't, you may need a more specific setup.
export DISPLAY=:0
export DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$(id -u)/bus"

# --- Script ---
# Exit if upower tool is not found
if ! command -v upower &> /dev/null; then
    exit 1
fi

# Find the first battery listed by upower
BATTERY_PATH=$(upower -e | grep 'battery' | head -n 1)

# Exit if no battery is found (e.g. on a desktop)
if [ -z "$BATTERY_PATH" ]; then
    exit 0
fi

PERCENTAGE=$(upower -i "$BATTERY_PATH" | grep 'percentage' | awk '{print $2}' | sed 's/%//')
STATE=$(upower -i "$BATTERY_PATH" | grep 'state' | awk '{print $2}')
SOUND_FILE="/usr/share/sounds/freedesktop/stereo/alarm-clock-elapsed.oga"

play_sound() {
    if [ -f "$SOUND_FILE" ] && command -v paplay &> /dev/null; then
        paplay "$SOUND_FILE" &
    fi
}

# Note: The conditions below use integer comparison (-ge, -le).
# This works because PERCENTAGE should be a number after sed.

if [[ "$PERCENTAGE" -ge "$HIGH_THRESHOLD" && "$STATE" == "charging" ]]; then
    notify-send -u critical -i dialog-warning "🟥 HIGH BATTERY ALERT" "Battery $PERCENTAGE% ho chuki hai! ⚡ Charger NIKAL DO!"
    play_sound
fi

if [[ "$PERCENTAGE" -le "$LOW_THRESHOLD" && "$STATE" == "discharging" ]]; then
    notify-send -u critical -i dialog-error "⚡ LOW BATTERY ALERT" "Battery $PERCENTAGE% par aa gayi hai! 🔌 Charger LAGA DO!"
    play_sound
fi