/**
 * ONE link to rule all our existing forms (LOTR reference, lol.)
 *
 * Whoever opens the link is sent to one of our 32 forms randomly:
 * 
 *
 * The 32 forms are already filled in below (Form 1 to Form 32).
 
 *
 * SETUP guide:
 * 1. Go to https://script.google.com -> "New project", paste this file, click Save.
 * 2. Choose "publishAll" and click Run. Allow the permissions.
 *    The log should show "Form N published" 32 times.
 * 3. Choose "testPick" and click Run: the log should show a link ending in /viewform.
 *    Open it in an incognito window to check that the form opens.
 * 4. Deploy -> New deployment -> gear icon -> Web app.
 *      Execute as: Me  and    Who has access: Anyone
 *    Click Deploy and copy the Web app URL (ends in /exec). That is the one link we have to share.
 *
 * Opening the link can take a few seconds, and there's a "welcome screen".
 * If you change FORM_LINKS later, use Deploy -> Manage deployments -> edit -> New version.
 */

const FORM_LINKS = [
  'https://docs.google.com/forms/d/1dxAT9suM7q49-2fTHAuf_o90HMoyI6OKqMkTQvZDMO4/edit', // Form 1
  'https://docs.google.com/forms/d/1Ywt2E8HCGSwso2GDZnNjrEj0YUqhXY6XdLQfjG-5_gk/edit', // Form 2
  'https://docs.google.com/forms/d/1vmpjyyxa3fl8-vbONzXoDLIx_yc609mCeNo6-w84v5M/edit', // Form 3
  'https://docs.google.com/forms/d/1zyD1j9yraG6eRNo020ISpYondKPkfRHAHwyT99B8Nd4/edit', // Form 4
  'https://docs.google.com/forms/d/1yWJAdIOiqRLTVQY7bI8XlJoua54oQt29IbPre5cl0X8/edit', // Form 5
  'https://docs.google.com/forms/d/13W_DQNpX1AmOg01GQj-xi-O1Ug4aFe1W9qg1d6qLe6g/edit', // Form 6
  'https://docs.google.com/forms/d/1-lY9w2lE-h_XgzUAjx31fA_X1RcgFLwjy7d7QM1foCA/edit', // Form 7
  'https://docs.google.com/forms/d/1BtoHPJMUbScpLfLR90pVROU0smxnWuHqbTnqUuVb8ME/edit', // Form 8
  'https://docs.google.com/forms/d/1ljaTVnG99s604LMtS30bFudWdYbe4YlFqaP_6DeVZE8/edit', // Form 9
  'https://docs.google.com/forms/d/1LyrMER6MWEgpZmfof1ct2AmLQeDnzLtH_VHVyST_NFc/edit', // Form 10
  'https://docs.google.com/forms/d/1S2oROtljgMn2ZeYeT0-QbuFo9G_pNxQ6RRig-3FMfpo/edit', // Form 11
  'https://docs.google.com/forms/d/1qPbGuuWIf6O3isLQnHF2vRa4fJip0bZ6-UxCYy-wEXA/edit', // Form 12
  'https://docs.google.com/forms/d/1-hTscvdBkppM2qPX_m6dLaMytjhWNJH9iT-a4C7cpNA/edit', // Form 13
  'https://docs.google.com/forms/d/1IRuZ2ARAmcsCT_JgWEFQspxKUFoqcG_cOnF37dVn_-w/edit', // Form 14
  'https://docs.google.com/forms/d/1IjINGYlwMX5LpgW1BSm3NBkK3FCZYzxuj-BdpvZDEKo/edit', // Form 15
  'https://docs.google.com/forms/d/1uCicsXSxk5HA7GkhZUApiOeYP4BCBfxFGsiUs40Ga-k/edit', // Form 16
  'https://docs.google.com/forms/d/1RkjOGc0EWKbYEmHT_eB4susDJuTyBfMAsZTSSNs_rYU/edit', // Form 17
  'https://docs.google.com/forms/d/1V2ZQHa5VyorU1A_m8i22d3byJJm7VjdrrUaPaawGjgA/edit', // Form 18
  'https://docs.google.com/forms/d/1hj49JAk28Q82OnlqUF35hOWjwWnzSZrfyfEOmWdimP0/edit', // Form 19
  'https://docs.google.com/forms/d/1p3WjI1ZE47Lii05--YO3r4IH_z3C7PwA4Bo36FX9H88/edit', // Form 20
  'https://docs.google.com/forms/d/1eh10LDzdVBRZau3v98vCs7pLshWQrn9-1F6eeAAhIo8/edit', // Form 21
  'https://docs.google.com/forms/d/1CVvXVWxPBFQczhvy5qeJlueFmMDka0X1GxQ1J1nG22o/edit', // Form 22
  'https://docs.google.com/forms/d/14wPS3pXCl8loS5aGbzL3F35SHxESwQtakbHg6v_kmRc/edit', // Form 23
  'https://docs.google.com/forms/d/11GlJeYsubAq_uBjJqc8ZmarHTHEq7OurZbqJvAmFtjE/edit', // Form 24
  'https://docs.google.com/forms/d/1M9gzPOB81vTEI3ad2CGCwZN1zw_7Li813bk2hN0xz1E/edit', // Form 25
  'https://docs.google.com/forms/d/1Au-xpQWch5nOSmcHHfQVO7CvOU7la_CDlknh_M8NRtI/edit', // Form 26
  'https://docs.google.com/forms/d/1o84ZuWtNY8FXQgC_CecB6RXetyUTglTI2J3pdgYNrIM/edit', // Form 27
  'https://docs.google.com/forms/d/1pg0U6RPSgQg7SY9zMfNbzeq13hDMMMXk9JZR5MIhtFY/edit', // Form 28
  'https://docs.google.com/forms/d/1LX_uGpuLt2UREgVdoPhM4g62N11ukPPGbmypiEnLNNw/edit', // Form 29
  'https://docs.google.com/forms/d/1HRjSX0Xkw-b7GLWqmymQJehvcMef818iPWAe0WsgYcM/edit', // Form 30
  'https://docs.google.com/forms/d/1lyts4JSWklu1o1ymp8azmPwXnESCEgaoDztDhwMYnrQ/edit', // Form 31
  'https://docs.google.com/forms/d/1ipZqiNXprxVumjGdfjXqMQd1njvytpdN1oIvMOe5Dok/edit', // Form 32
];

function doGet() {
  const url = pickForm();
  const html =
    '<!DOCTYPE html><html><head><base target="_top">' +
    '<meta name="viewport" content="width=device-width, initial-scale=1">' +
    '<style>body{font-family:Arial,sans-serif;text-align:center;margin-top:90px;color:#202124}' +
    'h1{font-size:26px;font-weight:600}p{font-size:17px;color:#5f6368}' +
    'a{display:inline-block;margin-top:24px;padding:14px 32px;background:#673ab7;color:#fff;' +
    'font-size:18px;border-radius:8px;text-decoration:none}</style></head><body>' +
    '<h1>Experiment in Cognitive Science</h1>' +
    '<p>Thank you for your interest in our experiment.</p>' +
    '<a href="' + url + '">Start the experiment</a>' +
    '</body></html>';
  return HtmlService.createHtmlOutput(html)
      .setTitle('Fabricated News Study')
      .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL);
}
function pickForm() {
  const i = Math.floor(Math.random() * FORM_LINKS.length);
  return FormApp.openByUrl(FORM_LINKS[i]).getPublishedUrl();
}

/** Run by hand: shows which form the next participant would get. */
function testPick() {
  Logger.log(pickForm());
}

/** Run by hand: shows how many responses each form has. */
function showCounts() {
  FORM_LINKS.forEach(function (link, i) {
    Logger.log('Form ' + (i + 1) + ': ' + FormApp.openByUrl(link).getResponses().length + ' responses');
  });
}

/** Run once: publishes all forms so that anyone with the link can answer. */
function publishAll() {
  FORM_LINKS.forEach(function (link, i) {
    try {
      const form = FormApp.openByUrl(link);
      if (typeof form.setPublished === 'function') form.setPublished(true);
      form.setAcceptingResponses(true);
      Logger.log('Form ' + (i + 1) + ' published: ' + form.getPublishedUrl());
    } catch (e) {
      Logger.log('Form ' + (i + 1) + ' FAILED: ' + e.message);
    }
  });
}
