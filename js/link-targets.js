(function () {
  'use strict';

  function updateLink(link) {
    var url;
    try {
      url = new URL(link.getAttribute('href'), document.baseURI);
    } catch (_) {
      return;
    }
    if (url.protocol !== 'http:' && url.protocol !== 'https:') return;

    var internal = url.hostname === window.location.hostname ||
      url.hostname === 'phancanhtrinh.com' ||
      url.hostname === 'www.phancanhtrinh.com';
    if (internal) {
      link.removeAttribute('target');
    } else {
      link.setAttribute('target', '_blank');
      link.relList.add('noopener', 'noreferrer');
    }
  }

  function updateLinks(root) {
    if (root.matches && root.matches('a[href], area[href]')) updateLink(root);
    if (root.querySelectorAll) root.querySelectorAll('a[href], area[href]').forEach(updateLink);
  }

  updateLinks(document);
  new MutationObserver(function (changes) {
    changes.forEach(function (change) {
      if (change.type === 'attributes') updateLink(change.target);
      else change.addedNodes.forEach(updateLinks);
    });
  }).observe(document.documentElement, {
    childList: true,
    subtree: true,
    attributes: true,
    attributeFilter: ['href']
  });
})();
