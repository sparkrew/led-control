# LED Control System Documentation

## Project Overview

This project implements a JavaScript-based LED control system for DMX512 LED tubes using a Raspberry Pi. The system communicates with a T-790K LED controller via Art-Net protocol over TCP/IP network, enabling real-time control of addressable RGB LED strips.

## System Architecture

### Hardware Components

1. **Raspberry Pi** - Main control unit running Node.js
2. **T-790K LED Controller** - 8-port DMX512/Art-Net controller
3. **DMX512 LED Tube** - 24 pixels/meter, 360-degree RGB LED strip
4. **Power Supply** - Mean Well LRS-350-24 (24V, 350W)

### Software Stack

- **Node.js** - JavaScript runtime environment
- **artnet** - Art-Net protocol library for network DMX control
- **dmx** - DMX512 protocol library (alternative interface)

### Communication Protocol

The system uses **Art-Net** protocol, which is an Ethernet-based protocol for transmitting DMX512 data over TCP/IP networks. This allows the Raspberry Pi to control LEDs without requiring a physical DMX interface.

## Technical Specifications

### LED Configuration
- **Pixels per meter**: 24
- **Channels per pixel**: 3 (RGB)
- **Total channels per meter**: 72
- **Protocol**: DMX512 via Art-Net

### Controller Configuration
- **Model**: T-790K
- **Ports**: 8 output ports
- **Max pixels per port**: 170/512/1024 (chip-dependent)
- **Communication**: TCP/IP (100M/Gigabit)
- **Protocols supported**: DMX512, Art-Net, SPI/TTL

## Implementation Details

### Core Module (`index.js`)

The `LEDController` class provides the main interface for LED control:

#### Key Features:
- **Pixel-level control**: Set individual LED colors
- **Bulk operations**: Set all LEDs simultaneously
- **Built-in effects**: Rainbow and chase animations
- **Color conversion**: HSV to RGB conversion for smooth color transitions

#### Main Methods:

```javascript
// Initialize controller
const leds = new LEDController({
  protocol: 'artnet',
  host: '192.168.1.100',
  pixelsPerMeter: 24,
  tubeLength: 1
});

// Set individual pixel
leds.setPixel(index, r, g, b);

// Set all pixels
leds.setAll(r, g, b);

// Update LED strip
leds.update();

// Effects
leds.rainbow(offset);
leds.chase(position, width, r, g, b);
```

### Data Flow

1. **Application Layer**: JavaScript code creates color data
2. **Buffer Management**: RGB values stored in Uint8Array buffer
3. **Protocol Layer**: Art-Net packets created from buffer data
4. **Network Layer**: UDP packets sent to controller IP address
5. **Controller**: T-790K receives Art-Net, converts to DMX512
6. **LED Strip**: Receives DMX512 data, displays colors

## Example Applications

### 1. Simple Test (`examples/simple-test.js`)
Demonstrates basic color control:
- Red, green, blue, white color tests
- Clear function
- Sequential color display

### 2. Rainbow Effect (`examples/rainbow-effect.js`)
Creates smooth rainbow animation:
- Continuous color cycling
- Configurable speed
- Smooth transitions using HSV color space

### 3. Chase Effect (`examples/chase-effect.js`)
Implements chasing light pattern:
- Moving light effect
- Configurable width and color
- Smooth motion

## Network Configuration

### Requirements
- Raspberry Pi and controller on same network
- Controller IP address configured
- Network connectivity verified

### Setup Steps
1. Connect T-790K controller to network via Ethernet
2. Note controller IP address (from LCD display or router)
3. Update `host` parameter in code
4. Verify connection with ping test

## Performance Characteristics

- **Update Rate**: 20-30 FPS (frames per second)
- **Latency**: <50ms (network dependent)
- **Channel Capacity**: 512 channels per universe
- **Pixel Limit**: Up to 170 pixels per port (WS2812B)

## Error Handling

The implementation includes:
- Range checking for pixel indices
- Color value clamping (0-255)
- Connection error handling
- Graceful shutdown on exit

## Future Enhancements

Potential improvements:
- Web-based control interface
- Real-time audio visualization
- Pattern library expansion
- Multi-universe support
- DMX512 direct interface support

## Testing

### Test Procedure
1. Hardware connection verification
2. Network connectivity test
3. Basic color output test
4. Effect animation test
5. Performance measurement

### Expected Results
- All LEDs respond to color commands
- Smooth animation at 20+ FPS
- No visible flickering
- Correct color reproduction

## References

- Art-Net Protocol Specification
- DMX512-A Standard
- T-790K Controller Manual
- Node.js Documentation
- Raspberry Pi GPIO Documentation

## Conclusion

This project successfully demonstrates network-based LED control using modern web technologies (Node.js) on embedded systems (Raspberry Pi). The Art-Net protocol provides a flexible, scalable solution for LED control without requiring specialized hardware interfaces.

