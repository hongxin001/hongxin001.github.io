// Mobile nav toggle
(function () {
  var toggle = document.getElementById('nav-toggle');
  if (!toggle) return;
  toggle.addEventListener('click', function () {
    document.getElementById('nav-links').classList.toggle('open');
  });
})();

// Collapsible sections
document.querySelectorAll('.collapsible-header').forEach(function (btn) {
  btn.addEventListener('click', function () {
    this.parentElement.classList.toggle('open');
  });
});

// Show more / less for talks
(function () {
  var toggle = document.getElementById('talks-toggle');
  if (!toggle) return;
  var list = document.getElementById('talks-list');
  toggle.addEventListener('click', function () {
    var expanded = list.classList.toggle('expanded');
    toggle.textContent = expanded ? 'Show less' : 'Show more';
  });
})();
