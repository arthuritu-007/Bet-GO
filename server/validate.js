// BetGO — validación explícita de entradas (tipos, longitudes, rangos, enums, email).

export class HttpError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

export function fail(status, message) {
  throw new HttpError(status, message);
}

export function badRequest(message) {
  throw new HttpError(400, message);
}

export function notFound(message = 'No encontrado') {
  throw new HttpError(404, message);
}

export function conflict(message) {
  throw new HttpError(409, message);
}

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function isEmail(value) {
  return typeof value === 'string' && value.length <= 254 && EMAIL_RE.test(value);
}

export function reqString(body, field, { min = 1, max = 255 } = {}) {
  const v = body?.[field];
  if (typeof v !== 'string') badRequest(`'${field}' debe ser texto`);
  const s = v.trim();
  if (s.length < min) badRequest(`'${field}' debe tener al menos ${min} caracteres`);
  if (s.length > max) badRequest(`'${field}' no puede superar ${max} caracteres`);
  return s;
}

export function optString(body, field, { min = 0, max = 255 } = {}) {
  const v = body?.[field];
  if (v === undefined || v === null) return undefined;
  return reqString(body, field, { min, max });
}

export function reqEmail(body, field = 'email') {
  const v = body?.[field];
  if (typeof v !== 'string' || !isEmail(v)) badRequest('Email inválido');
  return v.trim().toLowerCase();
}

export function reqInt(body, field, { min = -Infinity, max = Infinity } = {}) {
  const v = body?.[field];
  if (typeof v !== 'number' || !Number.isInteger(v)) badRequest(`'${field}' debe ser un entero`);
  if (v < min || v > max) badRequest(`'${field}' fuera de rango (${min}–${max})`);
  return v;
}

export function optInt(body, field, opts) {
  if (body?.[field] === undefined || body?.[field] === null) return undefined;
  return reqInt(body, field, opts);
}

export function reqNumber(body, field, { min = -Infinity, max = Infinity } = {}) {
  const v = body?.[field];
  if (typeof v !== 'number' || !Number.isFinite(v)) badRequest(`'${field}' debe ser un número`);
  if (v < min || v > max) badRequest(`'${field}' fuera de rango (${min}–${max})`);
  return v;
}

export function optNumber(body, field, opts) {
  if (body?.[field] === undefined || body?.[field] === null) return undefined;
  return reqNumber(body, field, opts);
}

export function reqEnum(body, field, values) {
  const v = body?.[field];
  if (typeof v !== 'string' || !values.includes(v)) {
    badRequest(`'${field}' debe ser uno de: ${values.join(', ')}`);
  }
  return v;
}

export function optEnum(body, field, values) {
  if (body?.[field] === undefined || body?.[field] === null) return undefined;
  return reqEnum(body, field, values);
}

export function reqBool01(body, field) {
  const v = body?.[field];
  if (v !== 0 && v !== 1 && v !== true && v !== false) {
    badRequest(`'${field}' debe ser 0 o 1`);
  }
  return v === true || v === 1 ? 1 : 0;
}

export function reqIntArray(body, field, { min = 0, max = 100, itemMin = -Infinity, itemMax = Infinity } = {}) {
  const v = body?.[field];
  if (!Array.isArray(v)) badRequest(`'${field}' debe ser una lista`);
  if (v.length < min || v.length > max) badRequest(`'${field}' debe tener entre ${min} y ${max} elementos`);
  for (const item of v) {
    if (typeof item !== 'number' || !Number.isInteger(item) || item < itemMin || item > itemMax) {
      badRequest(`'${field}' contiene un valor inválido`);
    }
  }
  return v;
}

/** Parsea un entero de query string con validación. */
export function queryInt(value, field, { min = -Infinity, max = Infinity } = {}) {
  if (value === undefined || value === '') return undefined;
  const n = Number(value);
  if (!Number.isInteger(n)) badRequest(`'${field}' debe ser un entero`);
  if (n < min || n > max) badRequest(`'${field}' fuera de rango (${min}–${max})`);
  return n;
}

export function queryEnum(value, field, values) {
  if (value === undefined || value === '') return undefined;
  if (!values.includes(value)) badRequest(`'${field}' debe ser uno de: ${values.join(', ')}`);
  return value;
}

export function queryText(value, field, { max = 120 } = {}) {
  if (value === undefined || value === '') return undefined;
  if (typeof value !== 'string' || value.length > max) badRequest(`'${field}' inválido`);
  return value;
}
