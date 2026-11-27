const { timingSafeEqual } = require('node:crypto');
const { HttpError } = require('./errors');
function adminAuth(expected) {
  return (req, res, next) => {
    const raw = req.get('Authorization') || '';
    const token = raw.startsWith('Bearer ') ? raw.slice(7) : '';
    const left = Buffer.from(token), right = Buffer.from(expected);
    if (left.length !== right.length || !timingSafeEqual(left, right)) return next(new HttpError(401, 'Credencial administrativa inválida'));
    next();
  };
}
module.exports = { adminAuth };
