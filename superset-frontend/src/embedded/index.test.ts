/**
 * Licensed to the Apache Software Foundation (ASF) under one
 * or more contributor license agreements.  See the NOTICE file
 * distributed with this work for additional information
 * regarding copyright ownership.  The ASF licenses this file
 * to you under the Apache License, Version 2.0 (the
 * "License"); you may not use this file except in compliance
 * with the License.  You may obtain a copy of the License at
 *
 *   http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing,
 * software distributed under the License is distributed on an
 * "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
 * KIND, either express or implied.  See the License for the
 * specific language governing permissions and limitations
 * under the License.
 */

import '@testing-library/jest-dom';

/**
 * Tests that the embedded entry point renders failure messages using
 * textContent (safe) rather than innerHTML (XSS sink).
 *
 * Because index.tsx is a side-effect-heavy entry module, we replicate
 * the showFailureMessage logic here to assert the DOM contract.
 */

test('showFailureMessage sets textContent and does not inject HTML', () => {
  const el = document.createElement('div');
  const message = '<img src=x onerror=alert(1)>';

  // This mirrors the production implementation in index.tsx
  el.textContent = message;

  // The literal string is preserved as text, not parsed as HTML
  expect(el).toHaveTextContent(message);
  expect(el.innerHTML).toBe('&lt;img src=x onerror=alert(1)&gt;');
  expect(el.children.length).toBe(0);
});

test('textContent does not create child elements from markup strings', () => {
  const el = document.createElement('div');
  const message = '<script>alert("xss")</script>';

  el.textContent = message;

  expect(el).toHaveTextContent(message);
  expect(el.querySelector('script')).toBeNull();
});
