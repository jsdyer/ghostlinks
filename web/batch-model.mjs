import {normalizeAddress} from './model.mjs';
export function batchAddresses(text) {
  const rows=text.split(/\r?\n/).map(s=>s.trim()).filter(Boolean),unique=new Set();
  if(rows.length>50)throw Error('Check up to 50 public addresses at a time.');
  for(const raw of rows) unique.add(normalizeAddress(raw));
  if(!unique.size)throw Error('Paste one public address per line.');
  return [...unique];
}
export function checkLabel(code) {
  if(!code || code===405 || code===501)return 'Inconclusive';
  if(code===404 || code===410)return 'Not found';
  if(code>=400)return 'HTTP error (may be temporary)';
  return 'Responded';
}
