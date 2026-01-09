# Complete Setup Checklist

Print this page and check off each step as you complete it.

## Phase 1: Hardware Assembly

### Power Supply Setup
- [ ] Power supply unplugged from wall
- [ ] AC power cord connected to power supply input
- [ ] Voltage switch set correctly (110V or 220V)
- [ ] Power supply output terminals identified (V+ and V-)
- [ ] Multimeter ready for voltage test (optional)

### Controller Setup
- [ ] T-790K controller placed in safe location
- [ ] Controller power input terminals identified
- [ ] Ethernet port accessible
- [ ] Controller LCD display visible

### LED Tube Setup
- [ ] LED tube unrolled/positioned
- [ ] Connection wires identified (power and data)
- [ ] Tube length measured (for pixel count)
- [ ] Tube connection end identified

### Raspberry Pi Setup
- [ ] Raspberry Pi OS installed on microSD card
- [ ] MicroSD card inserted in Raspberry Pi
- [ ] Power adapter connected to Raspberry Pi
- [ ] Ethernet cable ready (or WiFi configured)

---

## Phase 2: Wiring

### Power Connections
- [ ] Power supply V+ connected to controller V+ input
- [ ] Power supply V- connected to controller V- input
- [ ] All connections tight and secure
- [ ] No exposed wires
- [ ] Ground connections verified (if applicable)

### LED Tube Connections
- [ ] LED tube power wires connected to controller Port 1
- [ ] LED tube data wire connected to controller Port 1
- [ ] All connections secure
- [ ] Wire polarity correct (if applicable)

### Network Connections
- [ ] Ethernet cable connected to Raspberry Pi
- [ ] Ethernet cable connected to router/switch
- [ ] Ethernet cable connected to controller
- [ ] All network cables secure

---

## Phase 3: Power On and Verification

### Initial Power On
- [ ] All connections double-checked
- [ ] Power supply plugged into wall outlet
- [ ] Power supply turned on
- [ ] Power supply LED indicator on
- [ ] Voltage measured (should be ~24V) - optional

### Controller Verification
- [ ] Controller powered on
- [ ] Controller LCD display showing information
- [ ] Controller IP address noted: _______________
- [ ] Controller status LEDs normal

### Raspberry Pi Verification
- [ ] Raspberry Pi powered on
- [ ] Raspberry Pi booted successfully
- [ ] Raspberry Pi connected to network
- [ ] Raspberry Pi IP address noted: _______________

---

## Phase 4: Network Configuration

### Network Verification
- [ ] Both devices on same network
- [ ] Router/switch powered on
- [ ] Network cables all connected

### IP Address Configuration
- [ ] Controller IP address: _______________
- [ ] Raspberry Pi IP address: _______________
- [ ] Both IPs in same subnet (e.g., 192.168.1.x)

### Connectivity Test
- [ ] Ping test from Raspberry Pi to controller
- [ ] Ping successful (packets received)
- [ ] Network latency acceptable (<10ms)

**Ping Command:**
```bash
ping [CONTROLLER_IP]
# Example: ping 192.168.1.100
```

---

## Phase 5: Software Installation

### Node.js Installation
- [ ] Raspberry Pi updated: `sudo apt update && sudo apt upgrade -y`
- [ ] Node.js repository added
- [ ] Node.js installed: `sudo apt-get install -y nodejs`
- [ ] Node.js version verified: `node --version` (should be v18+)
- [ ] npm version verified: `npm --version`

### Project Setup
- [ ] Project files copied to Raspberry Pi
- [ ] Navigated to project directory: `cd led-control`
- [ ] Dependencies installed: `npm install`
- [ ] Installation successful (no errors)

### Configuration
- [ ] Controller IP address updated in code files
- [ ] Pixel count configured (24 pixels/meter)
- [ ] Tube length configured (1 meter = 24 pixels)

**Files to edit:**
- [ ] `examples/simple-test.js`
- [ ] `examples/rainbow-effect.js`
- [ ] `examples/chase-effect.js`

---

## Phase 6: Testing

### Test 1: Basic Connectivity
- [ ] Network ping test successful
- [ ] Controller responds to ping
- [ ] No network errors

### Test 2: Simple Color Test
- [ ] Test file executed: `node examples/simple-test.js`
- [ ] LEDs turn RED
- [ ] LEDs turn GREEN
- [ ] LEDs turn BLUE
- [ ] LEDs turn WHITE
- [ ] LEDs turn OFF
- [ ] Test completes successfully

### Test 3: Rainbow Effect
- [ ] Rainbow test executed: `node examples/rainbow-effect.js`
- [ ] Smooth color animation visible
- [ ] No flickering
- [ ] Colors transition smoothly
- [ ] Test stopped with Ctrl+C

### Test 4: Chase Effect
- [ ] Chase test executed: `node examples/chase-effect.js`
- [ ] Moving light effect visible
- [ ] Motion is smooth
- [ ] Test stopped with Ctrl+C

### Test 5: Manual Control
- [ ] Manual test created and executed
- [ ] Individual pixels respond
- [ ] Colors are accurate
- [ ] All functions working

---

## Phase 7: Final Verification

### System Status
- [ ] All hardware powered on
- [ ] All connections secure
- [ ] Network stable
- [ ] Software running without errors

### Functionality Check
- [ ] LED control working
- [ ] Colors accurate
- [ ] Effects smooth
- [ ] No flickering
- [ ] Response time acceptable

### Documentation
- [ ] IP addresses documented
- [ ] Configuration noted
- [ ] Any issues documented
- [ ] Setup process understood

---

## Troubleshooting Notes

**If LEDs don't light:**
- [ ] Power supply voltage checked
- [ ] Connections verified
- [ ] Controller status checked
- [ ] LED tube tested with controller test mode

**If network fails:**
- [ ] Cables checked
- [ ] IP addresses verified
- [ ] Router/switch checked
- [ ] Firewall settings reviewed

**If colors wrong:**
- [ ] RGB channel order checked
- [ ] DMX address verified
- [ ] Code configuration reviewed

---

## Success Criteria

✅ **System is working when:**
- LEDs respond to all color commands
- Network communication stable
- Effects run smoothly
- No flickering or errors
- All pixels functional

---

## Notes Section

**Controller IP:** _______________

**Raspberry Pi IP:** _______________

**LED Tube Length:** _______________ meters

**Total Pixels:** _______________

**Issues Encountered:**
_________________________________
_________________________________
_________________________________

**Solutions Applied:**
_________________________________
_________________________________
_________________________________

---

## Completion

- [ ] All tests passed
- [ ] System fully functional
- [ ] Documentation complete
- [ ] Ready for use!

**Date Completed:** _______________

**Time Taken:** _______________

