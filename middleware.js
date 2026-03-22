const fs = require('fs');
const path = require('path');

module.exports = function (req, res, next) {
  if (req.method === 'POST' && req.url === '/save_model') {
    let body = '';
    
    // Collect the data chunks from the browser POST request
    req.on('data', chunk => {
      body += chunk.toString();
    });
    
    req.on('end', () => {
      try {
        // Write it directly to the root project folder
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
    // Forward any other requests (like requesting the HTML, or CSS) back to Budo
    next();
  }
};
