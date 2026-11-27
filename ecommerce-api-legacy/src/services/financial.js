const { repositories } = require('../models/repositories');
function financialService(database) {
  return () => database.read(async sql => {
    const rows = await repositories(sql).financialRows();
    const courses = new Map();
    for (const row of rows) {
      if (!courses.has(row.course_id)) courses.set(row.course_id, { course: row.title, revenue: 0, students: [] });
      const course = courses.get(row.course_id);
      if (row.enrollment_id !== null) {
        if (row.status === 'PAID') course.revenue += row.amount;
        course.students.push({ student: row.name || 'Unknown', paid: row.amount || 0 });
      }
    }
    return [...courses.values()];
  });
}
module.exports = { financialService };
