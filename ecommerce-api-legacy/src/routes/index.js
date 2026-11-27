const { Router } = require('express');
const { asyncHandler } = require('../middlewares/errors');
const { adminAuth } = require('../middlewares/auth');
function routes(controller, token) {
  const router = Router(), authenticate = adminAuth(token);
  router.post('/checkout', asyncHandler(controller.checkout));
  router.get('/admin/financial-report', authenticate, asyncHandler(controller.financial));
  router.delete('/users/:id', authenticate, asyncHandler(controller.deleteUser));
  return router;
}
module.exports = { routes };
