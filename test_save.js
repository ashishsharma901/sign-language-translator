const http = require('http');
const req = http.request({
  hostname: 'localhost',
  port: 9967,
  path: '/save_model',
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  }
}, res => {
  let data = '';
  res.on('data', c => data+=c);
  res.on('end', () => console.log('Response:', res.statusCode, data));
});
req.write('{"test": true}');
req.end();
