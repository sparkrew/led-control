# Quick Start Guide - 5 Minute Setup

## Fastest Path to Working LEDs

### Step 1: Physical Connections (2 minutes)

1. **Power Supply → Controller**
   - Connect 24V power supply to T-790K controller
   - Power on supply

2. **LED Tube → Controller**
   - Connect LED tube to Port 1 of controller
   - Ensure data wire connected

3. **Network**
   - Connect Raspberry Pi to network (Ethernet or WiFi)
   - Connect controller to same network

### Step 2: Find Controller IP (1 minute)

```bash
# On Raspberry Pi
ping 192.168.1.100
# If no response, try:
ping 192.168.1.101
ping 192.168.1.102
# Or check router admin panel for device list
```

### Step 3: Install Software (1 minute)

```bash
# Install Node.js
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Install project
cd led-control
npm install
```

### Step 4: Configure and Test (1 minute)

```bash
# Edit IP address
nano examples/simple-test.js
# Change: host: '192.168.1.100' to your controller IP

# Run test
node examples/simple-test.js
```

### Expected Result

LEDs should:
1. Turn RED
2. Turn GREEN  
3. Turn BLUE
4. Turn WHITE
5. Turn OFF

**If it works**: You're done! 🎉

**If not**: See INTEGRATION_GUIDE.md for detailed troubleshooting

