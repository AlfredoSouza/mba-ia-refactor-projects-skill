const { repositories } = require('../models/repositories');
const { hashPassword, verifyPassword } = require('../adapters/passwords');
const { HttpError } = require('../middlewares/errors');

function validateCheckout(body) {
  if (!body || typeof body !== 'object' || Array.isArray(body)) throw new HttpError(400, 'Bad Request');
  const { usr: customerName, eml: customerEmail, pwd: password, c_id: courseId, card } = body;
  if (typeof customerName !== 'string' || !customerName.trim() ||
      typeof customerEmail !== 'string' || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(customerEmail) ||
      typeof password !== 'string' || !password || password.length > 1024 ||
      !Number.isSafeInteger(courseId) || courseId <= 0 ||
      typeof card !== 'string' || !/^\d{1,19}$/.test(card)) throw new HttpError(400, 'Bad Request');
  return { customerName, customerEmail, password, courseId, card };
}
function checkoutService(database, paymentSimulator, logger) {
  return async body => {
    const input = validateCheckout(body);
    const result = await database.transaction(async sql => {
      const repo = repositories(sql);
      const course = await repo.course(input.courseId);
      if (!course) throw new HttpError(404, 'Curso não encontrado');
      let user = await repo.userByEmail(input.customerEmail);
      if (user && !(await verifyPassword(input.password, user.pass))) throw new HttpError(401, 'Credenciais inválidas');
      const status = await paymentSimulator.authorize(input.card);
      if (status !== 'PAID') throw new HttpError(400, 'Pagamento recusado');
      if (!user) user = await repo.createUser(input.customerName, input.customerEmail, await hashPassword(input.password));
      const enrollment = await repo.enroll(user.id, course.id);
      await repo.pay(enrollment.id, course.price, status);
      await repo.audit(`Checkout curso ${course.id} por ${user.id}`);
      return { msg: 'Sucesso', enrollment_id: enrollment.id };
    });
    logger.info({ event: 'checkout_processed', enrollment_id: result.enrollment_id });
    return result;
  };
}
module.exports = { checkoutService, validateCheckout };
