(function () {
  "use strict";

  var THEME_KEY = "aoc-theme";

  function applyTheme(theme) {
    var resolved = theme === "light" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", resolved);

    var toggleBtn = document.getElementById("theme-toggle");
    var icon = document.getElementById("theme-toggle-icon");
    var label = document.getElementById("theme-toggle-label");
    if (toggleBtn) {
      toggleBtn.setAttribute("aria-pressed", resolved === "light" ? "true" : "false");
      toggleBtn.setAttribute(
        "aria-label",
        resolved === "light" ? "Switch to Midnight Dark theme" : "Switch to Daylight Light theme"
      );
    }
    if (icon) {
      icon.textContent = resolved === "light" ? "\uD83C\uDF19" : "\u2600\uFE0F";
    }
    if (label) {
      label.textContent = resolved === "light" ? "Dark" : "Light";
    }
  }

  function initThemeToggle() {
    var current = document.documentElement.getAttribute("data-theme") || "dark";
    applyTheme(current);

    var toggleBtn = document.getElementById("theme-toggle");
    if (!toggleBtn) return;

    toggleBtn.addEventListener("click", function () {
      var active = document.documentElement.getAttribute("data-theme") || "dark";
      var next = active === "dark" ? "light" : "dark";
      applyTheme(next);
      try {
        localStorage.setItem(THEME_KEY, next);
      } catch (err) {}
    });
  }

  function initDropdown() {
    var dropdown = document.getElementById("years-dropdown");
    if (!dropdown) return;

    document.addEventListener("click", function (event) {
      if (dropdown.open && !dropdown.contains(event.target)) {
        dropdown.open = false;
      }
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && dropdown.open) {
        dropdown.open = false;
      }
    });
  }

  function initDrawer() {
    var shell = document.getElementById("site-shell");
    var openBtn = document.getElementById("sidebar-toggle");
    var closeBtn = document.getElementById("drawer-close");
    var backdrop = document.getElementById("drawer-backdrop");
    var sidebar = document.getElementById("site-sidebar");
    if (!shell || !openBtn || !sidebar) return;

    function setOpen(isOpen) {
      shell.classList.toggle("is-drawer-open", isOpen);
      openBtn.setAttribute("aria-expanded", isOpen ? "true" : "false");
      if (isOpen && closeBtn) {
        closeBtn.focus();
      } else if (!isOpen && document.activeElement && sidebar.contains(document.activeElement)) {
        openBtn.focus();
      }
    }

    openBtn.addEventListener("click", function () {
      setOpen(!shell.classList.contains("is-drawer-open"));
    });

    if (closeBtn) {
      closeBtn.addEventListener("click", function () {
        setOpen(false);
      });
    }

    if (backdrop) {
      backdrop.addEventListener("click", function () {
        setOpen(false);
      });
    }

    sidebar.addEventListener("click", function (event) {
      if (window.innerWidth < 1024 && event.target.closest("a")) {
        setOpen(false);
      }
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && shell.classList.contains("is-drawer-open")) {
        setOpen(false);
      }
    });

    window.addEventListener("resize", function () {
      if (window.innerWidth >= 1024 && shell.classList.contains("is-drawer-open")) {
        shell.classList.remove("is-drawer-open");
        openBtn.setAttribute("aria-expanded", "false");
      }
    });
  }

  function fallbackCopy(text) {
    var area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.left = "-9999px";
    document.body.appendChild(area);
    area.select();
    try {
      document.execCommand("copy");
    } finally {
      document.body.removeChild(area);
    }
  }

  function copyText(text, onDone) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(onDone).catch(function () {
        fallbackCopy(text);
        onDone();
      });
      return;
    }
    fallbackCopy(text);
    onDone();
  }

  function detectLanguage(container) {
    var match = container.className.match(/language-([a-z0-9_-]+)/i);
    if (match && match[1] && match[1] !== "plaintext") {
      return match[1];
    }
    return "code";
  }

  function initCopyCode() {
    var article = document.getElementById("article-content");
    if (!article) return;

    var blocks = article.querySelectorAll("div.highlighter-rouge, figure.highlight, .prose > pre");
    blocks.forEach(function (block) {
      if (block.parentElement && block.parentElement.closest("div.highlighter-rouge, figure.highlight")) {
        return;
      }

      var container = block;
      var codeElement = block.querySelector("pre code") || block.querySelector("pre");
      if (!codeElement) return;

      if (block.tagName.toLowerCase() === "pre") {
        var wrapper = document.createElement("div");
        wrapper.className = "highlighter-rouge";
        block.parentNode.insertBefore(wrapper, block);
        wrapper.appendChild(block);
        container = wrapper;
      }

      if (container.querySelector(".code-toolbar")) return;

      var toolbar = document.createElement("div");
      toolbar.className = "code-toolbar";

      var langLabel = document.createElement("span");
      langLabel.className = "code-toolbar__lang";
      langLabel.textContent = detectLanguage(container);

      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "copy-code-btn";
      btn.textContent = "Copy";
      btn.setAttribute("aria-label", "Copy code snippet");

      var resetTimer = null;
      btn.addEventListener("click", function () {
        var text = (codeElement.textContent || "").replace(/\n$/, "");
        copyText(text, function () {
          btn.textContent = "Copied!";
          btn.classList.add("is-copied");
          if (resetTimer) clearTimeout(resetTimer);
          resetTimer = setTimeout(function () {
            btn.textContent = "Copy";
            btn.classList.remove("is-copied");
          }, 1600);
        });
      });

      toolbar.appendChild(langLabel);
      toolbar.appendChild(btn);
      container.insertBefore(toolbar, container.firstChild);
    });
  }

  function slugify(text) {
    return text
      .toLowerCase()
      .trim()
      .replace(/[^a-z0-9\s-]/g, "")
      .replace(/\s+/g, "-")
      .replace(/-+/g, "-");
  }

  function initToc() {
    var shell = document.getElementById("site-shell");
    var article = document.getElementById("article-content");
    var tocAside = document.getElementById("site-toc");
    var tocNav = document.getElementById("toc-nav");
    if (!shell || !article || !tocAside || !tocNav) return;

    var rawHeadings = Array.prototype.slice.call(article.querySelectorAll("h2, h3"));
    var headings = rawHeadings.filter(function (heading) {
      if (heading.id === "page-navigation") return false;
      if (heading.closest(".walkthrough-header") || heading.closest(".not-found-card")) return false;
      return true;
    });

    if (headings.length < 2) {
      tocAside.hidden = true;
      shell.classList.remove("has-toc");
      return;
    }

    var usedIds = {};
    var list = document.createElement("ul");
    list.className = "toc-list";

    var linkById = {};
    headings.forEach(function (heading) {
      if (!heading.id) {
        var baseId = slugify(heading.textContent || "section") || "section";
        var candidate = baseId;
        var suffix = 2;
        while (usedIds[candidate] || document.getElementById(candidate)) {
          candidate = baseId + "-" + suffix;
          suffix += 1;
        }
        heading.id = candidate;
      }
      usedIds[heading.id] = true;

      var listItem = document.createElement("li");
      var link = document.createElement("a");
      link.href = "#" + heading.id;
      link.textContent = heading.textContent.trim();
      link.className = "toc-link" + (heading.tagName.toLowerCase() === "h3" ? " toc-link--h3" : "");
      listItem.appendChild(link);
      list.appendChild(listItem);
      linkById[heading.id] = link;
    });

    tocNav.innerHTML = "";
    tocNav.appendChild(list);
    tocAside.hidden = false;
    shell.classList.add("has-toc");

    function setActiveLink(targetId) {
      Object.keys(linkById).forEach(function (id) {
        linkById[id].classList.toggle("is-active", id === targetId);
      });
    }

    setActiveLink(headings[0].id);

    if ("IntersectionObserver" in window) {
      var observer = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              setActiveLink(entry.target.id);
            }
          });
        },
        { rootMargin: "-76px 0px -70% 0px", threshold: 0 }
      );
      headings.forEach(function (heading) {
        observer.observe(heading);
      });
    }
  }

  function initSearch() {
    var modal = document.getElementById("site-search-modal");
    var openBtn = document.getElementById("search-open-btn");
    var input = document.getElementById("site-search-input");
    var resultsEl = document.getElementById("site-search-results");
    var statusEl = document.getElementById("site-search-status");
    if (!modal || !openBtn || !input || !resultsEl || !statusEl) return;

    var indexUrl = modal.getAttribute("data-index-url") || "/search.json";
    var indexData = null;
    var activeScope = "all";
    var selectedIdx = 0;
    var currentMatches = [];

    function escapeHtml(text) {
      return String(text || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    function scoreItem(item, terms) {
      if (!terms.length) return 1;
      var titleL = (item.title || "").toLowerCase();
      var tagsL = (item.tags || []).join(" ").toLowerCase();
      var excerptL = (item.excerpt || "").toLowerCase();
      var yearL = item.year ? String(item.year) : "";
      var total = 0;
      for (var i = 0; i < terms.length; i++) {
        var t = terms[i];
        var s = 0;
        if (titleL.indexOf(t) !== -1) s += 12;
        if (tagsL.indexOf(t) !== -1) s += 9;
        if (yearL === t) s += 8;
        if (excerptL.indexOf(t) !== -1) s += 3;
        if (s === 0) return 0;
        total += s;
      }
      return total;
    }

    function renderResults() {
      if (!indexData) return;
      var query = input.value.trim().toLowerCase();
      var terms = query ? query.split(/\s+/).filter(Boolean) : [];

      var matches = [];
      for (var i = 0; i < indexData.length; i++) {
        var item = indexData[i];
        if (activeScope !== "all" && item.kind !== activeScope) continue;
        var sc = scoreItem(item, terms);
        if (sc > 0) matches.push({ item: item, score: sc });
      }

      matches.sort(function (a, b) {
        if (b.score !== a.score) return b.score - a.score;
        return (b.item.year || 0) - (a.item.year || 0) || (a.item.day || 0) - (b.item.day || 0);
      });

      currentMatches = matches.slice(0, 25);
      selectedIdx = 0;
      statusEl.textContent = matches.length + " match" + (matches.length === 1 ? "" : "es");

      if (!currentMatches.length) {
        resultsEl.innerHTML = '<li class="search-modal__empty">No matching pages found. Try another keyword or tag.</li>';
        return;
      }

      resultsEl.innerHTML = currentMatches
        .map(function (entry, idx) {
          var it = entry.item;
          var tagsHtml = (it.tags || [])
            .slice(0, 5)
            .map(function (t) {
              return '<span class="search-result-tag">' + escapeHtml(t) + "</span>";
            })
            .join("");
          return (
            '<li class="search-result-item" role="option">' +
            '<a class="search-result-link' + (idx === 0 ? " is-selected" : "") + '" href="' + escapeHtml(it.url) + '" data-idx="' + idx + '">' +
            '<div class="search-result-top">' +
            '<span class="search-result-title">' + escapeHtml(it.title) + "</span>" +
            '<span class="search-result-kind">' + escapeHtml(it.kind) + "</span>" +
            "</div>" +
            '<p class="search-result-excerpt">' + escapeHtml(it.excerpt) + "</p>" +
            (tagsHtml ? '<div class="search-result-tags">' + tagsHtml + "</div>" : "") +
            "</a></li>"
          );
        })
        .join("");
    }

    function updateSelection(newIdx) {
      var links = resultsEl.querySelectorAll(".search-result-link");
      if (!links.length) return;
      selectedIdx = (newIdx + links.length) % links.length;
      links.forEach(function (el, i) {
        el.classList.toggle("is-selected", i === selectedIdx);
      });
      links[selectedIdx].scrollIntoView({ block: "nearest" });
    }

    function ensureIndexLoaded() {
      if (indexData) {
        renderResults();
        return;
      }
      statusEl.textContent = "Loading index...";
      fetch(indexUrl)
        .then(function (resp) {
          return resp.json();
        })
        .then(function (data) {
          indexData = Array.isArray(data) ? data : [];
          renderResults();
        })
        .catch(function () {
          statusEl.textContent = "Failed to load search index";
        });
    }

    function openModal() {
      modal.hidden = false;
      ensureIndexLoaded();
      input.focus();
      input.select();
    }

    function closeModal() {
      modal.hidden = true;
    }

    openBtn.addEventListener("click", openModal);
    modal.querySelectorAll("[data-search-close]").forEach(function (el) {
      el.addEventListener("click", closeModal);
    });

    modal.querySelectorAll("[data-search-scope]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        activeScope = btn.getAttribute("data-search-scope") || "all";
        modal.querySelectorAll("[data-search-scope]").forEach(function (b) {
          b.classList.toggle("is-active", b === btn);
        });
        renderResults();
        input.focus();
      });
    });

    input.addEventListener("input", renderResults);
    input.addEventListener("keydown", function (event) {
      if (event.key === "ArrowDown") {
        event.preventDefault();
        updateSelection(selectedIdx + 1);
      } else if (event.key === "ArrowUp") {
        event.preventDefault();
        updateSelection(selectedIdx - 1);
      } else if (event.key === "Enter" && currentMatches[selectedIdx]) {
        event.preventDefault();
        window.location.href = currentMatches[selectedIdx].item.url;
      } else if (event.key === "Escape") {
        event.preventDefault();
        closeModal();
      }
    });

    document.addEventListener("keydown", function (event) {
      var tag = (event.target && event.target.tagName) || "";
      var inField = tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || (event.target && event.target.isContentEditable);
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        if (modal.hidden) openModal();
        else closeModal();
      } else if (!inField && event.key === "/" && modal.hidden) {
        event.preventDefault();
        openModal();
      } else if (event.key === "Escape" && !modal.hidden) {
        closeModal();
      }
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initThemeToggle();
    initDropdown();
    initDrawer();
    initCopyCode();
    initToc();
    initSearch();
  });
})();
