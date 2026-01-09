/**
 * Simple test script for LED control
 * 
 * This script demonstrates basic LED control functionality
 */

const LEDController = require('../index');

// Initialize controller
// Update the host IP address to match your T-790K controller
const leds = new LEDController({
  protocol: 'artnet', // or 'dmx'
  host: '192.168.1.100', // Change to your controller's IP address
  pixelsPerMeter: 24,
  tubeLength: 1 // 1 meter tube
});

console.log('Starting LED test...');

// Test 1: Set all LEDs to red
console.log('Test 1: Setting all LEDs to red');
leds.setAll(255, 0, 0);
leds.update();
setTimeout(() => {
  // Test 2: Set all LEDs to green
  console.log('Test 2: Setting all LEDs to green');
  leds.setAll(0, 255, 0);
  leds.update();
  
  setTimeout(() => {
    // Test 3: Set all LEDs to blue
    console.log('Test 3: Setting all LEDs to blue');
    leds.setAll(0, 0, 255);
    leds.update();
    
    setTimeout(() => {
      // Test 4: Set all LEDs to white
      console.log('Test 4: Setting all LEDs to white');
      leds.setAll(255, 255, 255);
      leds.update();
      
      setTimeout(() => {
        // Test 5: Clear all LEDs
        console.log('Test 5: Clearing all LEDs');
        leds.clear();
        
        setTimeout(() => {
          console.log('Test complete!');
          process.exit(0);
        }, 1000);
      }, 2000);
    }, 2000);
  }, 2000);
}, 2000);

