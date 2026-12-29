export const words = {
  en: {
    name: "Verdikt", switchTo: "العربية",
    heading: "Put your idea on trial.",
    intro: "Two AI sides argue about it, a Judge questions you, and you get a verdict.",
    step1: "Write your idea", step2: "Watch the trial", step3: "Get your verdict",
    simulation: "AI simulation, not real news",
    tickerLabel: "News ticker", tickerTag: "Now in court", pause: "Pause", play: "Play",
    ticker: ["AI simulation, not real news", "Every trial is about an idea typed on this page",
      "The verdict is an AI opinion, not market research", "Cited notes open as footnotes",
      "You may tell the Judge \"I don't know\""],
    castCue: "Choose a side to hear what it does.",
    saysProsecutor: "I attack your idea. I look for weak points, risks and reasons it could fail.",
    saysDefender: "I stand up for your idea. I argue its strengths and answer the doubts.",
    roleProsecutor: "Argues against the idea", roleDefender: "Argues for the idea",
    formTitle: "Write your idea",
    disclaimer: "The verdict is an AI opinion, not market research. It can be wrong.",
    caseFile: "The idea on trial",
    ideaLabel: "The idea", ideaHint: "What it is and what problem it solves.",
    userLabel: "Target user", userHint: "Who needs it most.",
    revenueLabel: "How it makes money", revenueHint: "Who pays, and for what.",
    fileCase: "Start the trial",
    examples: "Try an example. It only fills in the form.",
    replay: "Watch a recorded trial", replayHint: "A real earlier run, replayed. No API key needed.",
    recordedTag: "Recorded trial.", recordedNote: "This is a replay of a real earlier run, not a live trial. Recorded:",
    recordedAnswer: "The answer given in this recording", continueReplay: "Continue to the verdict",
    privacy: "Your text is sent to NVIDIA's AI service to run the trial. This site does not store it.",
    prosecutor: "Prosecutor", defender: "Defender", interview: "Witness interview", judge: "The Judge",
    answerLabel: "Your answer", giveAnswer: "Answer the Judge",
    headline: { build: "Court backs “%”", fix: "Court sends “%” back for repairs", drop: "Court drops “%”" },
    verdict: "Verdict", build: "Build it", fix: "Fix it first", drop: "Drop it",
    problem: "Problem", market: "Market", originality: "Originality", difficulty: "Difficulty",
    scoresTitle: "The scores", colMeasure: "Measure", colScore: "Score", colReason: "Why",
    difficultyNote: "10 is hardest to build",
    strongestProsecution: "Strongest point against", strongestDefense: "Strongest point for",
    tests: "Three next steps", passIf: "Passes if:",
    download: "Download the front page", again: "Put another idea on trial",
    downloadError: "The image could not be created. Try again.",
    exhibit: "Footnote", assumption: "Assumption:", unsupported: "No note supports this point.",
    answersPoint: "Answers point",
    retry: "Try again", skip: "Skip animations",
    s_prosecution: "The Prosecutor is preparing the case against you.",
    s_prosecution_speaking: "The Prosecutor is speaking.",
    s_defense: "The Defender is preparing a reply.",
    s_defense_speaking: "The Defender is speaking.",
    s_question: "The Judge is choosing a question.",
    s_answer: "You are on the witness stand.",
    s_verdict: "The Judge is deciding.",
    s_done: "The court has ruled.",
    e_too_short_idea: "Describe the idea in at least 20 characters.",
    e_too_short: "Fill in this field with at least 3 characters.",
    e_answer: "Write an answer first. \"I don't know\" is allowed.",
    e_invalid_input: "The court could not accept this text. Start again with shorter text.",
    e_rate_limited: "This site has reached its own hourly request limit. Wait up to an hour, then try again.",
    e_quota: "The AI service has reached its usage limit, so no result was made. Wait a minute and try again.",
    e_no_key: "There is no NVIDIA API key yet. Paste one into the .env file, then stop and start the site.",
    e_key_rejected: "NVIDIA did not accept the API key. Check the key in the .env file, then stop and start the site.",
    e_model_not_found: "This model is not available to your key. Check CHAT_MODEL in the .env file, then stop and start the site.",
    e_notes_model: "The note-search model could not be loaded. It is downloaded once, so check the internet connection and try again.",
    e_stray_words: "The AI kept mixing in words from another language, so its answer was thrown out. Try again.",
    e_offline: "The AI service could not be reached. Check that this computer is online, then try again.",
    e_no_recording: "The recorded trial could not be opened.",
    e_model_output: "The AI gave an answer that broke the court's rules twice, so it was thrown out. Try again.",
    e_model_unavailable: "The AI service did not respond. Try again.",
    e_network: "The site's server is not running. Start it again with run.bat or run.sh, then try again.",
  },
  ar: {
    name: "Verdikt", switchTo: "English",
    heading: "ضع فكرتك أمام المحكمة",
    intro: "طرفان من الذكاء الاصطناعي يتجادلان حولها، وقاضٍ يوجّه إليك سؤالًا، ثم يصدر الحكم.",
    step1: "اكتب فكرتك", step2: "تابع المحاكمة", step3: "اعرف الحكم",
    simulation: "محاكاة بالذكاء الاصطناعي، وليست خبرًا حقيقيًا",
    tickerLabel: "شريط الأخبار", tickerTag: "في المحكمة الآن", pause: "إيقاف", play: "تشغيل",
    ticker: ["محاكاة بالذكاء الاصطناعي، وليست خبرًا حقيقيًا", "كل محاكمة تدور حول فكرة كُتبت في هذه الصفحة",
      "الحكم رأي من الذكاء الاصطناعي وليس بحثًا للسوق", "المذكرات المستشهَد بها تُفتح كحواشٍ",
      "يمكنك أن تجيب القاضي: «لا أعرف»"],
    castCue: "اختر أحد الطرفين لتعرف دوره.",
    saysProsecutor: "أنا أهاجم فكرتك: أبحث عن نقاط ضعفها ومخاطرها وكل سبب قد يُفشلها.",
    saysDefender: "أنا أدافع عن فكرتك: أُبرز نقاط قوتها وأردّ على الشكوك.",
    roleProsecutor: "يقدّم الحجج ضد الفكرة", roleDefender: "يقدّم الحجج لصالح الفكرة",
    formTitle: "اكتب فكرتك",
    disclaimer: "الحكم رأي من الذكاء الاصطناعي وليس بحثًا للسوق، وقد يكون خاطئًا.",
    caseFile: "الفكرة أمام المحكمة",
    ideaLabel: "الفكرة", ideaHint: "ما هي؟ وما المشكلة التي تحلها؟",
    userLabel: "المستخدم المستهدف", userHint: "من أكثر الناس حاجة إليها؟",
    revenueLabel: "مصدر الربح", revenueHint: "من يدفع؟ ومقابل ماذا؟",
    fileCase: "ابدأ المحاكمة",
    examples: "جرّب فكرة جاهزة. الزر يملأ النموذج فقط.",
    replay: "شاهد محاكمة مسجّلة", replayHint: "إعادة عرض لمحاكمة حقيقية سابقة، ولا تحتاج إلى مفتاح API.",
    recordedTag: "محاكمة مسجّلة.", recordedNote: "هذه إعادة عرض لمحاكمة حقيقية سابقة، وليست محاكمة مباشرة. سُجّلت:",
    recordedAnswer: "الإجابة المقدَّمة في هذا التسجيل", continueReplay: "تابع إلى الحكم",
    privacy: "يُرسَل نصك إلى خدمة الذكاء الاصطناعي من NVIDIA لإجراء المحاكمة، ولا يحتفظ به هذا الموقع.",
    prosecutor: "الادعاء", defender: "الدفاع", interview: "استجواب الشاهد", judge: "القاضي",
    answerLabel: "إجابتك", giveAnswer: "أجب القاضي",
    headline: { build: "المحكمة تؤيد «%»", fix: "المحكمة تطلب إصلاح «%» أولًا", drop: "المحكمة ترفض «%»" },
    verdict: "الحكم", build: "ابدأ التنفيذ", fix: "أصلحها أولًا", drop: "اتركها",
    problem: "المشكلة", market: "السوق", originality: "الأصالة", difficulty: "الصعوبة",
    scoresTitle: "الدرجات", colMeasure: "المعيار", colScore: "الدرجة", colReason: "السبب",
    difficultyNote: "10 تعني الأصعب تنفيذًا",
    strongestProsecution: "أقوى حجة ضد الفكرة", strongestDefense: "أقوى حجة لصالح الفكرة",
    tests: "ثلاث خطوات تالية", passIf: "علامة النجاح:",
    download: "نزّل الصفحة الأولى", again: "حاكِم فكرة أخرى",
    downloadError: "تعذّر إنشاء الصورة. حاول مرة أخرى.",
    exhibit: "حاشية", assumption: "افتراض:", unsupported: "لا توجد مذكرة تدعم هذه الحجة.",
    answersPoint: "رد على الحجة",
    retry: "حاول مرة أخرى", skip: "تخطَّ الحركات",
    s_prosecution: "يُعدّ الادعاء حججه ضد فكرتك.",
    s_prosecution_speaking: "الادعاء يتحدث.",
    s_defense: "يُعدّ الدفاع رده.",
    s_defense_speaking: "الدفاع يتحدث.",
    s_question: "يختار القاضي سؤاله.",
    s_answer: "أنت الآن على منصة الشهود.",
    s_verdict: "القاضي يتداول الحكم.",
    s_done: "صدر حكم المحكمة.",
    e_too_short_idea: "صف الفكرة في 20 حرفًا على الأقل.",
    e_too_short: "اكتب 3 أحرف على الأقل في هذه الخانة.",
    e_answer: "اكتب إجابة أولًا. يمكنك أن تقول «لا أعرف».",
    e_invalid_input: "لم تقبل المحكمة هذا النص. ابدأ من جديد بنص أقصر.",
    e_rate_limited: "بلغ الموقع حد الطلبات المسموح به في الساعة. انتظر مدة تصل إلى ساعة ثم حاول مجددًا.",
    e_quota: "بلغت خدمة الذكاء الاصطناعي حد الاستخدام، ولذلك لم تصدر أي نتيجة. انتظر دقيقة ثم حاول مرة أخرى.",
    e_no_key: "لا يوجد مفتاح NVIDIA API بعد. ضع المفتاح في ملف .env ثم أوقف الموقع وشغّله من جديد.",
    e_key_rejected: "لم تقبل NVIDIA المفتاح. تحقق منه في ملف .env ثم أوقف الموقع وشغّله من جديد.",
    e_model_not_found: "هذا النموذج غير متاح لمفتاحك. تحقق من CHAT_MODEL في ملف .env ثم أوقف الموقع وشغّله من جديد.",
    e_notes_model: "تعذّر تحميل نموذج البحث في المذكرات. يُنزَّل هذا النموذج مرة واحدة، فتحقق من الاتصال بالإنترنت وحاول مرة أخرى.",
    e_stray_words: "ظل الذكاء الاصطناعي يُدخل كلمات من لغة أخرى، فاستُبعدت إجابته. حاول مرة أخرى.",
    e_offline: "تعذّر الوصول إلى خدمة الذكاء الاصطناعي. تأكد من اتصال هذا الجهاز بالإنترنت ثم حاول مرة أخرى.",
    e_no_recording: "تعذّر فتح المحاكمة المسجّلة.",
    e_model_output: "خالفت إجابة الذكاء الاصطناعي قواعد المحكمة مرتين فاستُبعدت. حاول مرة أخرى.",
    e_model_unavailable: "لم تستجب خدمة الذكاء الاصطناعي. حاول مرة أخرى.",
    e_network: "خادم الموقع متوقف. شغّله من جديد باستخدام run.bat أو run.sh ثم حاول مرة أخرى.",
  },
};

let current = "en";
export const lang = () => current;

/** Sets a label by key, so a later language switch can update it. */
export function label(el, key) {
  el.dataset.i18n = key;
  el.textContent = words[current][key];
  return el;
}

export function setLanguage(next) {
  current = next;
  document.documentElement.lang = next;
  document.documentElement.dir = next === "ar" ? "rtl" : "ltr";
  document.title = words[next].name;
  for (const el of document.querySelectorAll("[data-i18n]")) el.textContent = words[next][el.dataset.i18n];
  for (const el of document.querySelectorAll("[data-i18n-label]")) el.setAttribute("aria-label", words[next][el.dataset.i18nLabel]);
}

const DANGLING = /(\s+(a|an|the|of|for|in|on|to|with|and|or|that|who|where|by|from|they|their|its|is|are|من|في|إلى|على|عن|عبر|مع|أو|ثم|قبل|بعد|التي|الذي))+$/i;

/** The front-page headline: the court's decision about the user's own words, cut at a word if long. */
export function headline(language, decision, idea) {
  const LIMIT = 56;
  let topic = idea.trim().replace(/\s+/g, " ").split(/[.!?؟:؛;]\s|[.!?؟]$/)[0];
  const clause = topic.split(/[,،]/)[0];
  if (topic.length > LIMIT && clause.length >= 15) topic = clause;
  if (topic.length > LIMIT) {
    topic = topic.slice(0, LIMIT + 1).replace(/\s+\S*$/, "").slice(0, LIMIT).replace(DANGLING, "");
    topic += "..."; // Lalezar draws the single "…" character as one dot.
  }
  return words[language].headline[decision].replace("%", () => topic);
}
