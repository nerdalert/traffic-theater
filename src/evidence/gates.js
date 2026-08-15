export function requireGate(condition, message, details = {}) {
  if (!condition) throw new Error(`${message}: ${JSON.stringify(details)}`);
  return { name: message, passed: true, details };
}

export function phaseSummary(name, records) {
  const statuses = records.map(record => record.status);
  return { name, count: records.length, successful: statuses.filter(status => status >= 200 && status < 300).length, statuses };
}
