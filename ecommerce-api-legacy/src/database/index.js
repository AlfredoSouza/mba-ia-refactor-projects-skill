const sqlite3 = require('sqlite3');
const { hashPassword } = require('../adapters/passwords');

async function openDatabase(config) {
  const connection = await new Promise((resolve, reject) => {
    const db = new sqlite3.Database(config.databasePath, error => error ? reject(error) : resolve(db));
  });
  const sql = {
    run: (statement, values = []) => new Promise((resolve, reject) => connection.run(statement, values, function(error) {
      error ? reject(error) : resolve({ id: this.lastID, changes: this.changes });
    })),
    get: (statement, values = []) => new Promise((resolve, reject) => connection.get(statement, values, (error, row) => error ? reject(error) : resolve(row))),
    all: (statement, values = []) => new Promise((resolve, reject) => connection.all(statement, values, (error, rows) => error ? reject(error) : resolve(rows))),
  };
  // A whole unit of work owns the connection; reads cannot interleave with a transaction.
  let queue = Promise.resolve();
  function exclusive(work) {
    const result = queue.then(work);
    queue = result.catch(() => {});
    return result;
  }
  const database = {
    read: work => exclusive(() => work(sql)),
    transaction: work => exclusive(async () => {
      await sql.run('BEGIN IMMEDIATE');
      try {
        const result = await work(sql);
        await sql.run('COMMIT');
        return result;
      } catch (error) {
        await sql.run('ROLLBACK');
        throw error;
      }
    }),
    close: () => exclusive(() => new Promise((resolve, reject) => connection.close(error => error ? reject(error) : resolve()))),
  };
  try {
    await sql.run('PRAGMA foreign_keys = ON');
    await sql.run('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, pass TEXT NOT NULL)');
    await sql.run('CREATE TABLE IF NOT EXISTS courses (id INTEGER PRIMARY KEY, title TEXT, price REAL NOT NULL CHECK(price >= 0), active INTEGER)');
    await sql.run('CREATE TABLE IF NOT EXISTS enrollments (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT, course_id INTEGER NOT NULL REFERENCES courses(id))');
    await sql.run('CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER UNIQUE NOT NULL REFERENCES enrollments(id), amount REAL NOT NULL, status TEXT NOT NULL)');
    await sql.run('CREATE TABLE IF NOT EXISTS audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)');
    if (config.seed && (await sql.get('SELECT COUNT(*) AS total FROM courses')).total === 0) {
      const password = await hashPassword(config.seedPassword);
      await database.transaction(async tx => {
        const user = await tx.run('INSERT INTO users(name,email,pass) VALUES (?,?,?)', ['Leonan', 'leonan@fullcycle.com.br', password]);
        const course = await tx.run('INSERT INTO courses(title,price,active) VALUES (?,?,?)', ['Clean Architecture', 997, 1]);
        await tx.run('INSERT INTO courses(title,price,active) VALUES (?,?,?)', ['Docker', 497, 1]);
        const enrollment = await tx.run('INSERT INTO enrollments(user_id,course_id) VALUES (?,?)', [user.id, course.id]);
        await tx.run('INSERT INTO payments(enrollment_id,amount,status) VALUES (?,?,?)', [enrollment.id, 997, 'PAID']);
      });
    }
    return database;
  } catch (error) {
    await database.close();
    throw error;
  }
}
module.exports = { openDatabase };
