/* FinDaily 前端渲染：加载 data/items.json，按日期 + 分类渲染。 */
(function () {
  const CATEGORIES = [
    { key: "markets", zh: "市场", en: "Markets" },
    { key: "macro", zh: "宏观", en: "Macro" },
    { key: "companies", zh: "公司", en: "Companies" },
    { key: "tech", zh: "科技", en: "Tech" },
    { key: "opinion", zh: "观点", en: "Opinion" },
  ];

  const SOURCE_COLORS = {
    cna: "#2563eb",
    straits_times: "#0f766e",
    business_times: "#b45309",
    wsj: "#1e3a5f",
    economist: "#c62828",
    ft: "#d97706",
  };

  const CN_DIGITS = ["〇", "一", "二", "三", "四", "五", "六", "七", "八", "九"];
  const WEEKDAYS = ["日", "一", "二", "三", "四", "五", "六"];

  function yearToCn(y) {
    return String(y).split("").map((d) => CN_DIGITS[+d]).join("");
  }

  function dayToCn(n) {
    if (n < 10) return CN_DIGITS[n];
    if (n === 10) return "十";
    if (n < 20) return "十" + CN_DIGITS[n % 10];
    if (n % 10 === 0) return CN_DIGITS[Math.floor(n / 10)] + "十";
    return CN_DIGITS[Math.floor(n / 10)] + "十" + CN_DIGITS[n % 10];
  }

  function cnDate(dateStr) {
    const [y, m, d] = dateStr.split("-").map(Number);
    const wd = new Date(y, m - 1, d).getDay();
    return `${yearToCn(y)}年${dayToCn(m)}月${dayToCn(d)}日　星期${WEEKDAYS[wd]}`;
  }

  function shortDate(dateStr) {
    const [y, m, d] = dateStr.split("-").map(Number);
    return `${m}月${d}日`;
  }

  function volLabel(dateStr) {
    return `VOL.${dateStr.replace(/-/g, ".")}`;
  }

  function el(tag, cls, text) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = text;
    return node;
  }

  function groupByDate(items) {
    const map = new Map();
    for (const it of items) {
      if (!map.has(it.date)) map.set(it.date, []);
      map.get(it.date).push(it);
    }
    return Array.from(map.entries()).sort((a, b) => (a[0] < b[0] ? 1 : -1));
  }

  function renderDateNav(dates, activeDate) {
    const nav = document.getElementById("date-nav");
    nav.innerHTML = "";
    const shown = dates.slice(0, 10);
    for (const d of shown) {
      const btn = el("button", d === activeDate ? "active" : "", shortDate(d));
      btn.onclick = () => render(d);
      nav.appendChild(btn);
    }
  }

  function renderToc(counts) {
    const toc = document.getElementById("toc");
    toc.innerHTML = "";
    CATEGORIES.forEach((c, i) => {
      const a = el("a", "");
      a.href = "#sec-" + c.key;
      const num = el("span", "num", String(i + 1).padStart(2, "0"));
      a.appendChild(num);
      a.appendChild(document.createTextNode(`${c.zh} ${c.en} · ${counts[c.key] || 0}`));
      toc.appendChild(a);
    });
  }

  function renderMain(items) {
    const main = document.getElementById("main");
    main.innerHTML = "";

    const byCat = {};
    for (const c of CATEGORIES) byCat[c.key] = [];
    for (const it of items) {
      (byCat[it.category] || byCat.markets).push(it);
    }

    CATEGORIES.forEach((c, i) => {
      const list = byCat[c.key];
      if (!list.length) return;

      const sec = el("section", "section");
      sec.id = "sec-" + c.key;

      const head = el("div", "section-head");
      head.appendChild(el("span", "section-num", String(i + 1).padStart(2, "0")));
      head.appendChild(el("span", "section-name", c.zh));
      head.appendChild(el("span", "section-name-en", c.en));
      head.appendChild(el("span", "section-count", `${list.length} 篇`));
      sec.appendChild(head);

      for (const it of list) {
        const div = el("div", "item");

        const meta = el("div", "item-meta");
        const dot = el("span", "source-dot");
        dot.style.background = SOURCE_COLORS[it.slug] || "#888";
        meta.appendChild(dot);
        meta.appendChild(el("span", "item-source", it.source));
        div.appendChild(meta);

        const title = el("div", "item-title");
        const a = el("a", "", it.title_zh);
        a.href = it.url;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
        title.appendChild(a);
        div.appendChild(title);

        if (it.title_en && it.title_en !== it.title_zh) {
          div.appendChild(el("div", "item-title-en", it.title_en));
        }

        if (it.summary) {
          div.appendChild(el("div", "item-summary", it.summary));
        }

        sec.appendChild(div);
      }

      main.appendChild(sec);
    });
  }

  function renderStats(items, byCat) {
    const stats = document.getElementById("stats");
    stats.innerHTML = "";
    const sources = new Set(items.map((i) => i.slug)).size;
    const rows = [
      [items.length, "今日条目"],
      [byCat.markets || 0, "市场"],
      [byCat.macro || 0, "宏观"],
      [byCat.companies || 0, "公司"],
      [byCat.tech || 0, "科技"],
      [byCat.opinion || 0, "观点"],
      [sources, "信源"],
    ];
    for (const [n, label] of rows) {
      const s = el("div", "stat");
      s.appendChild(el("div", "stat-num", String(n)));
      s.appendChild(el("div", "stat-label", label));
      stats.appendChild(s);
    }
  }

  function render(dateStr) {
    const byDate = groupByDate(window.DATA.items);
    const dates = byDate.map((d) => d[0]);
    const items = (byDate.find((d) => d[0] === dateStr) || [null, []])[1];

    document.getElementById("vol-info").textContent = volLabel(dateStr);
    document.getElementById("cn-date").textContent = cnDate(dateStr);

    const byCat = {};
    for (const it of items) byCat[it.category] = (byCat[it.category] || 0) + 1;

    renderDateNav(dates, dateStr);
    renderToc(byCat);
    renderMain(items);
    renderStats(items, byCat);
  }

  async function init() {
    try {
      const resp = await fetch("data/items.json");
      window.DATA = await resp.json();
    } catch (err) {
      document.getElementById("main").innerHTML =
        '<div class="empty">数据加载失败，请确认已生成 items.json</div>';
      return;
    }
    const items = window.DATA.items || [];
    if (!items.length) {
      document.getElementById("main").innerHTML = '<div class="empty">暂无数据</div>';
      return;
    }
    const latest = groupByDate(items)[0][0];
    render(latest);
  }

  init();
})();
