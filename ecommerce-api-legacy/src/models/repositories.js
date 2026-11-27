function repositories(sql) {
  return {
    course: id => sql.get('SELECT * FROM courses WHERE id = ? AND active = 1', [id]),
    userByEmail: email => sql.get('SELECT * FROM users WHERE email = ?', [email]),
    user: id => sql.get('SELECT id FROM users WHERE id = ?', [id]),
    createUser: (name, email, hash) => sql.run('INSERT INTO users(name,email,pass) VALUES (?,?,?)', [name, email, hash]),
    enroll: (userId, courseId) => sql.run('INSERT INTO enrollments(user_id,course_id) VALUES (?,?)', [userId, courseId]),
    pay: (enrollmentId, amount, status) => sql.run('INSERT INTO payments(enrollment_id,amount,status) VALUES (?,?,?)', [enrollmentId, amount, status]),
    audit: action => sql.run("INSERT INTO audit_logs(action,created_at) VALUES (?,datetime('now'))", [action]),
    hasEnrollments: id => sql.get('SELECT id FROM enrollments WHERE user_id = ? LIMIT 1', [id]),
    deleteUser: id => sql.run('DELETE FROM users WHERE id = ?', [id]),
    financialRows: () => sql.all(`SELECT c.id AS course_id, c.title, e.id AS enrollment_id, u.name,
      p.amount, p.status FROM courses c
      LEFT JOIN enrollments e ON e.course_id = c.id
      LEFT JOIN users u ON u.id = e.user_id
      LEFT JOIN payments p ON p.enrollment_id = e.id ORDER BY c.id, e.id`),
  };
}
module.exports = { repositories };
