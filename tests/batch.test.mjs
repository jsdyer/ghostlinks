import test from 'node:test';
import assert from 'node:assert/strict';
import {batchAddresses,checkLabel} from '../web/batch-model.mjs';
test('normalizes and deduplicates addresses while rejecting credentials',()=>{
  assert.deepEqual(batchAddresses('example.ca\nhttps://example.ca/'),['https://example.ca/']);
  assert.throws(()=>batchAddresses('https://name:password@example.ca/'));
  assert.throws(()=>batchAddresses('a.ca\n'.repeat(51)));
});
test('does not call blocked, unsupported or missing HTTP observations dead',()=>{
  assert.equal(checkLabel(null),'Inconclusive');assert.equal(checkLabel(405),'Inconclusive');
  assert.equal(checkLabel(404),'Not found');assert.equal(checkLabel(403),'HTTP error (may be temporary)');
});
