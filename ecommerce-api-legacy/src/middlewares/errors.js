class HttpError extends Error {
  constructor(status, message) { super(message); this.status = status; }
}
const asyncHandler = handler => (req, res, next) => Promise.resolve(handler(req, res)).catch(next);
function errorHandler(error, req, res, next) {
  if (res.headersSent) return next(error);
  const status = error instanceof HttpError ? error.status : error.type === 'entity.parse.failed' ? 400 : error.type === 'entity.too.large' ? 413 : 500;
  // Do not log the raw SQL error: SQLite errors can include parameters.
  res.status(status).send(status === 500 ? 'Erro interno' : error.message);
}
module.exports = { HttpError, asyncHandler, errorHandler };
