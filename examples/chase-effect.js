/**
 * Chase effect example
 * 
 * Creates a chasing light effect across the LED strip
 */

const LEDController = require('../index');

const leds = new LEDController({
  protocol: 'artnet',
  host: '192.168.1.100', // Change to your controller's IP address
  pixelsPerMeter: 24,
  tubeLength: 1
});

console.log('Starting chase effect...');
console.log('Press Ctrl+C to stop');

let position = 0;
const interval = setInterval(() => {
  leds.chase(position, 5, 0, 255, 255); // Cyan chase
  position = (position + 1) % leds.totalPixels;
}, 100); // Update every 100ms

// Handle cleanup on exit
process.on('SIGINT', () => {
  console.log('\nStopping chase effect...');
  clearInterval(interval);
  leds.clear();
  setTimeout(() => {
    process.exit(0);
  }, 100);
});

