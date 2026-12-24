// Link directly to guide headings. Queries and results stay on this device.
(() => {
  const dialog = document.querySelector('#search-dialog');
  if (!dialog?.showModal) return;
  const opener = document.querySelector('#open-search');
  const input = dialog.querySelector('#search');
  const form = input.form;
  const panel = form.querySelector('.search-results');
  const list = form.querySelector('#matches');
  const status = form.querySelector('#search-status');
  const guides = {
    visas: 'Visas',
    payments: 'Payments',
    apps: 'Apps',
    online: 'Internet',
    checklist: 'Checklist',
    'cities/index': 'Cities',
    'cities/beijing': 'Beijing',
    'cities/shanghai': 'Shanghai',
    'cities/guangzhou': 'Guangzhou',
    'cities/shenzhen': 'Shenzhen',
  };

  // Destination, result title, additional search terms. The first five are shortcuts.
  const topics = [
    [
      'visas#visa-free',
      '30-day visa-free entry',
      'visa waiver rules exemption eligibility passport requirements tourist countries list US USA United States American UK United Kingdom British Canada Canadian Australia Australian New Zealand France Germany Japan Korea Spain Netherlands Italy Brazil Russia Ireland Switzerland',
    ],
    [
      'payments#alipay',
      'Link a foreign card in Alipay',
      'qr pay wallet bank credit debit visa mastercard yuan add setup register',
    ],
    [
      'online#esim',
      'Travel eSIM',
      'sim card iphone apple mobile data phone install activation international plan',
    ],
    ['apps', 'Essential apps for China', 'download install phone must have travel chinese'],
    ['checklist', 'Trip checklist', 'before departure packing prepare print save travel planning'],
    ['payments', 'Payments in China', 'money pay'],
    ['online', 'Getting online in China', 'internet'],
    ['visas#mutual', 'Mutual visa exemptions', 'bilateral agreements passport'],
    ['visas#transit', 'Visa-free transit', 'layover onward ticket stopover airport'],
    ['visas#24-hour', '24-hour transit', 'airport layover stopover permit'],
    [
      'visas#240-hour',
      '240-hour visa-free transit',
      '10 day layover onward airport port route passport US USA United States American UK British Canada Australia Singapore Vietnam Japan Mexico',
    ],
    [
      'visas#hainan',
      'Hainan visa-free entry',
      '30 day Guangzhou airport Sanya US USA UK passport Canada Australia',
    ],
    ['visas#regional', 'Regional visa-free tours', 'group cruise guilin hong kong macao macau guangdong'],
    [
      'visas#apply',
      'Applying for a tourist visa',
      'apply application embassy documents requirements passport US USA United States American invitation letter booking',
    ],
    ['visas#arrival', 'Registration after arrival', 'police accommodation hotel address 12367 stay'],
    [
      'payments#wechat-pay',
      'Link a foreign card in WeChat Pay',
      'weixin qr wallet bank credit debit visa mastercard add setup passport register',
    ],
    ['payments#cards', 'Visa and Mastercard', 'foreign bank debit credit card acceptance payment'],
    ['payments#amex', 'American Express in China', 'amex wechat alipay card bank link add pay acceptance'],
    ['payments#fees', 'Alipay and WeChat Pay fees', 'card cost 3 percent 200 rmb yuan exchange rate refund'],
    ['payments#limits', 'Payment limits', 'alipay wechat pay foreign card transaction spending maximum'],
    ['payments#cash', 'Cash and ATMs', 'rmb currency yuan exchange money bank withdrawal cash'],
    [
      'payments#troubleshooting',
      'When a payment fails',
      'alipay wechat pay card declined problems failed sms bank verification',
    ],
    ['payments#alternatives', 'Other ways to pay', 'alipayhk gcash wallets terminal'],
    ['apps#wallets', 'Alipay and WeChat Pay apps', 'wallet mobile payments'],
    ['apps#messaging', 'Messaging with WeChat', 'chat contacts whatsapp weixin'],
    ['apps#maps', 'Maps and navigation', 'amap apple gaode google directions gps english offline'],
    [
      'apps#translation',
      'Translation apps',
      'translate translator language offline google baidu pleco chinese',
    ],
    ['apps#didi', 'Book a ride with DiDi', 'taxi cab uber hailing car transport'],
    [
      'apps#trains',
      'Train tickets with 12306',
      'rail railway high speed bullet book booking passport transport identity verification',
    ],
    ['apps#other-apps', 'Bank, airline and hotel apps', 'nia 12367 accommodations'],
    [
      'apps#cheat-sheet',
      'Phone number and card requirements',
      'chinese foreign international sms wechat alipay didi 12306 login registration',
    ],
    [
      'online#blocked',
      'Blocked apps and sites',
      'google maps whatsapp facebook youtube instagram x access restrictions',
    ],
    [
      'online#local-sim',
      'Local SIM cards',
      'chinese phone number mobile data airport buy passport china telecom',
    ],
    ['online#roaming', 'International roaming', 'home sim mobile data phone carrier sms plan'],
    ['online#wifi', 'Hotel and public Wi-Fi', 'wireless network google whatsapp access'],
    ['online#vpn', 'VPN rules', 'virtual private network legal restrictions google whatsapp'],
    [
      'online#compare',
      'Compare internet options',
      'online connection connectivity sim esim roaming data plan wifi',
    ],
    ['checklist#documents', 'Entry documents to save', 'passport hotel booking ticket'],
    ['checklist#phone', 'Phone and app checklist', 'translation offline sim unlock'],
    ['checklist#money', 'Money checklist', 'cash bank card payment'],
    ['checklist#arrival', 'On arrival', 'airport hotel phone passport'],
    [
      'cities/index',
      'Cities hub',
      'beijing shanghai guangzhou shenzhen city guides places hub neighbourhoods',
    ],
    [
      'cities/beijing',
      'Beijing city guide',
      'beijing peking 北京 capital daxing forbidden city great wall hutong metro',
    ],
    [
      'cities/shanghai',
      'Shanghai city guide',
      'shanghai 上海 pudong bund hongqiao maglev metro nanjing road',
    ],
    [
      'cities/beijing#arriving',
      'Arriving in Beijing',
      'capital airport daxing beijing south station airport express',
    ],
    [
      'cities/shanghai#arriving',
      'Arriving in Shanghai',
      'pudong hongqiao maglev metro line 2 airport link one-stop',
    ],
    [
      'cities/beijing#getting-around',
      'Getting around Beijing',
      'metro didi beijing pass tap to ride shared bikes subway',
    ],
    [
      'cities/shanghai#getting-around',
      'Getting around Shanghai',
      'metro didi bikes tap to ride daduhui pass maglev',
    ],
    [
      'cities/beijing#paying',
      'Paying in Beijing',
      'alipay wechat beijing pass airport payment',
    ],
    [
      'cities/shanghai#paying',
      'Paying in Shanghai',
      'alipay wechat one-stop pudong hongqiao payment counters',
    ],
    [
      'cities/guangzhou',
      'Guangzhou city guide',
      'guangzhou canton 广州 baiyun pazhou shamian metro dim sum',
    ],
    [
      'cities/shenzhen',
      'Shenzhen city guide',
      'shenzhen 深圳 baoan futian luohu metro hong kong checkpoint',
    ],
    [
      'cities/guangzhou#arriving',
      'Arriving in Guangzhou',
      'baiyun airport terminal 3 guangzhou south metro line 3',
    ],
    [
      'cities/shenzhen#arriving',
      'Arriving in Shenzhen',
      'baoan airport shenzhen north futian railway metro line 11',
    ],
    [
      'cities/guangzhou#getting-around',
      'Getting around Guangzhou',
      'metro tap to ride didi bikes subway',
    ],
    [
      'cities/shenzhen#getting-around',
      'Getting around Shenzhen',
      'metro shenzhen tong tap to ride didi bikes subway',
    ],
    [
      'cities/guangzhou#paying',
      'Paying in Guangzhou',
      'alipay wechat airport payment metro tap',
    ],
    [
      'cities/shenzhen#paying',
      'Paying in Shenzhen',
      'alipay wechat shenzhen tong metro tap',
    ],
    [
      'cities/guangzhou#entry',
      'Guangzhou entry and Hong Kong crossing',
      '240 hour transit pazhou west kowloon hong kong',
    ],
    [
      'cities/shenzhen#entry',
      'Shenzhen entry and Hong Kong checkpoints',
      'luohu futian shenzhen bay huanggang hong kong west kowloon',
    ],
  ];

  const ignore = new Set(
    'a an the and to for of on in with my is are does can do how i use need what which china get set up will work'.split(
      ' '
    )
  );
  function words(text) {
    return text
      .toLowerCase()
      .replace(/wi[ -]?fi/g, 'wifi')
      .replace(/(\d+)h\b/g, '$1 hour')
      .replace(/u\.s\.?/g, 'us')
      .replace(/u\.k\.?/g, 'uk')
      .split(/[^a-z0-9]+/)
      .filter(Boolean);
  }

  function find(query) {
    const terms = words(query).filter((word) => !ignore.has(word));
    if (!terms.length) return query.trim() ? [] : topics.slice(0, 5);
    return topics
      .map((topic) => {
        const [path, title, aliases] = topic;
        const name = words(title);
        const extra = words((guides[path.split('#')[0]] || '') + ' ' + aliases);
        let score = !path.includes('#') && (guides[path] || '').toLowerCase() === terms[0] ? 4 : 0;
        for (const term of terms) {
          const match = (word) => word === term || word + 's' === term;
          const prefix = (word) => term.length >= 2 && !/^\d+$/.test(term) && word.startsWith(term);
          if (name.some(match)) score += 5;
          else if (name.some(prefix)) score += 3;
          else if (extra.some(match)) score += 2;
          else if (extra.some(prefix)) score += 1;
          else return { topic, score: 0 };
        }
        return { topic, score };
      })
      .filter((hit) => hit.score)
      .sort((a, b) => b.score - a.score)
      .slice(0, 5)
      .map((hit) => hit.topic);
  }

  function show() {
    const results = find(input.value);
    list.replaceChildren();
    for (const [path, title] of results) {
      const [page, id] = path.split('#');
      const link = document.createElement('a');
      const root = /(?:^|\/)(?:zh|cities)(?:\/|$)/.test(location.pathname) ? '../' : '';
      link.href = root + page + '.html' + (id ? '#' + id : '');
      const label = document.createElement('span');
      label.textContent = title;
      const section = document.createElement('small');
      section.textContent = guides[page] || title;
      link.append(label, section);
      const item = document.createElement('li');
      item.append(link);
      list.append(item);
    }
    panel.hidden = false;
    status.textContent = !input.value.trim()
      ? 'Popular topics'
      : results.length
        ? results.length + (results.length === 1 ? ' match' : ' matches')
        : 'No matches. Try “visa”, “train” or “Alipay”.';
  }

  function openSearch() {
    if (dialog.open) return;
    show();
    dialog.showModal();
    input.focus();
    input.select();
  }
  function closeSearch() {
    if (!dialog.open) return;
    dialog.close();
    // Native focus restoration has no target when launched from the page itself.
    if (document.activeElement === document.body) opener.focus({ preventScroll: true });
  }

  opener.addEventListener('click', openSearch);
  dialog.querySelector('#close-search').addEventListener('click', closeSearch);
  dialog.addEventListener('click', (event) => {
    if (event.target.closest('a[href]')) {
      closeSearch();
    } else if (event.target === dialog) {
      const rect = dialog.getBoundingClientRect();
      if (
        event.clientX < rect.left ||
        event.clientX > rect.right ||
        event.clientY < rect.top ||
        event.clientY > rect.bottom
      )
        closeSearch();
    }
  });
  window.addEventListener('pagehide', closeSearch);
  document.addEventListener('keydown', (event) => {
    if (event.defaultPrevented || event.isComposing || event.repeat) return;
    if (dialog.open) {
      if (event.key === 'Escape') {
        event.preventDefault(); // Escape in a search input otherwise clears the text.
        closeSearch();
      }
      return;
    }
    if (
      event.altKey ||
      event.target.isContentEditable ||
      event.target.closest('input, textarea, select, [role="textbox"]')
    )
      return;
    const modified = event.ctrlKey || event.metaKey;
    if ((modified && event.key.toLowerCase() === 'k') || (!modified && event.key === '/')) {
      event.preventDefault();
      openSearch();
    }
  });

  input.addEventListener('input', show);
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    show();
    const first = list.querySelector('a');
    if (first && input.value.trim()) first.click();
    else input.focus();
  });
  form.addEventListener('keydown', (event) => {
    if (event.isComposing || !['ArrowDown', 'ArrowUp'].includes(event.key)) return;
    event.preventDefault();
    const cycle = [input, ...list.querySelectorAll('a')];
    const step = event.key === 'ArrowDown' ? 1 : -1;
    const current = Math.max(0, cycle.indexOf(event.target));
    cycle[(current + step + cycle.length) % cycle.length].focus();
  });

  opener.hidden = false;
  if (location.hash === '#search') openSearch();
})();
