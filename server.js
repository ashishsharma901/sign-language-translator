const budo = require('budo');
const fs = require('fs');
const path = require('path');

// Our custom interceptor for saving the file
const middleware = function (req, res, next) {
  if (req.method === 'POST' && req.url === '/save_model') {
    let body = '';
    req.on('data', chunk => {
      body += chunk.toString();
    });

    req.on('end', () => {
      try {
        fs.writeFileSync(path.join(__dirname, 'pretrained_model.json'), body);
        res.statusCode = 200;
        res.end(JSON.stringify({ status: "success" }));
      } catch (err) {
        console.error("Failed to write to file natively:", err);
        res.statusCode = 500;
        res.end(JSON.stringify({ error: err.message }));
      }
    });
  } else {
    next();
  }
};

// Start Budo programmatically
budo('main.js:dist/build.js', {
  live: true,
  host: 'localhost',
  stream: process.stdout,
  open: true,
  middleware: middleware
}).on('connect', function (ev) {
  console.log('Server running on %s', ev.uri);
  console.log('LiveReload running on port %s', ev.livePort);
}).on('update', function (buffer) {
  console.log('bundle - %d bytes', buffer.length);
});
