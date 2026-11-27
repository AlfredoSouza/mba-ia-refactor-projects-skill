const { repositories } = require('../models/repositories');
const { HttpError } = require('../middlewares/errors');
function userService(database) {
  return async rawId => {
    if (!/^\d+$/.test(rawId) || !Number.isSafeInteger(Number(rawId)) || Number(rawId) <= 0) throw new HttpError(400, 'ID inválido');
    await database.transaction(async sql => {
      const repo = repositories(sql), userId = Number(rawId);
      if (!(await repo.user(userId))) throw new HttpError(404, 'Usuário não encontrado');
      if (await repo.hasEnrollments(userId)) throw new HttpError(409, 'Usuário possui matrículas');
      await repo.deleteUser(userId);
    });
    return 'Usuário deletado com sucesso.';
  };
}
module.exports = { userService };
