/**
 * Rainbow effect example
 * 
 * Creates a smooth rainbow animation across the LED strip
 */

const LEDController = require('../index');

const leds = new LEDController({
  protocol: 'artnet',
  host: '192.168.1.100', // Change to your controller's IP address
  pixelsPerMeter: 24,
  tubeLength: 1
});

console.log('Starting rainbow effect...');
console.log('Press Ctrl+C to stop');

let offset = 0;
const interval = setInterval(() => {
  leds.rainbow(offset);
  offset = (offset + 2) % 255;
}, 50); // Update every 50ms for smooth animation

// Handle cleanup on exit
process.on('SIGINT', () => {
  console.log('\nStopping rainbow effect...');
  clearInterval(interval);
  leds.clear();
  setTimeout(() => {
    process.exit(0);
  }, 100);
});

