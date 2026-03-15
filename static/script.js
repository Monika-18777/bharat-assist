/* -----------------------------------------
   LOADER
----------------------------------------- */
function hideLoader() {
    const loader = document.getElementById("loader");
    if (loader) {
        setTimeout(() => {
            loader.style.opacity = "0";
            loader.style.pointerEvents = "none";
        }, 700);
    }
}


/* -----------------------------------------
   DARK MODE
----------------------------------------- */
function toggleDarkMode() {
    document.body.classList.toggle("dark-mode");

    if (document.body.classList.contains("dark-mode")) {
        localStorage.setItem("theme", "dark");
    } else {
        localStorage.removeItem("theme");
    }
}

window.addEventListener("load", () => {
    if (localStorage.getItem("theme") === "dark") {
        document.body.classList.add("dark-mode");
        const toggle = document.getElementById("darkModeToggle");
        if (toggle) toggle.checked = true;
    }
});


/* -----------------------------------------
   LANGUAGE SWITCH
----------------------------------------- */
const translations = {
    en: {
        welcome_title: "Welcome to Bharat Assist",
        welcome_sub: "Your AI-powered platform for Scheme Eligibility, Skill Matching & Digital Assistance.",

        card1: "Scheme Eligibility Checker",
        card1_sub: "Find Central + State schemes instantly",

        card2: "Skill & Training Matcher",
        card2_sub: "Get jobs & government training programs",

        card3: "AI Chatbot Assistant",
        card3_sub: "Ask anything about schemes, forms & jobs",

        scheme_title: "Scheme Eligibility Finder",
        scheme_sub: "Enter your details to find matching schemes.",
        age: "Age",
        gender: "Gender",
        male: "Male",
        female: "Female",
        income: "Annual Income",
        caste: "Caste Category",
        state: "State",
        occupation: "Occupation",
        disability: "Disability % (if any)",
        find_scheme: "Find My Schemes",

        skill_title: "Skill & Training Program Matcher",
        skill_sub: "Enter your skills & interests to find programs.",
        skills: "Your Skills",
        education: "Education Level",
        interests: "Your Interests",
        find_skill: "Find Skill Programs",

        results_title: "Your Matching Results 🎉",
        results_sub: "Here are the most suitable government schemes:",

        chat_title: "AI Chatbot Assistant 🤖"
    }
  
    // Tamil + Hindi can be added here like earlier
};

function switchLanguage() {
    const lang = document.getElementById("languageSwitcher").value;
    localStorage.setItem("lang", lang);

    document.querySelectorAll("[data-key]").forEach(el => {
        const key = el.getAttribute("data-key");
        if (translations[lang] && translations[lang][key]) {
            el.innerText = translations[lang][key];
        }
    });
}

window.addEventListener("load", () => {
    const saved = localStorage.getItem("lang") || "en";
    const selector = document.getElementById("languageSwitcher");
    if (selector) selector.value = saved;
    switchLanguage();
});


/* -----------------------------------------
   AUTO-FILL USER DETAILS
----------------------------------------- */
function saveUserDetails() {
    const details = {
        age: getValue("input[name='age']"),
        income: getValue("input[name='income']"),
        category: getValue("select[name='category']"),
        state: getValue("select[name='state']"),
        occupation: getValue("select[name='occupation']")
    };
    localStorage.setItem("userDetails", JSON.stringify(details));
}
function askQuick(text) {
    const input = document.querySelector(".chat-input");
    if (!input) return;
    input.value = text;
    document.querySelector(".chat-input-box").submit();
}


function getValue(selector) {
    const el = document.querySelector(selector);
    return el ? el.value : "";
}

function loadUserDetails() {
    const details = JSON.parse(localStorage.getItem("userDetails"));
    if (!details) return;

    setValue("input[name='age']", details.age);
    setValue("input[name='income']", details.income);
    setValue("select[name='category']", details.category);
    setValue("select[name='state']", details.state);
    setValue("select[name='occupation']", details.occupation);
}

function setValue(selector, value) {
    const el = document.querySelector(selector);
    if (el && value) el.value = value;
}


/* -----------------------------------------
   VOICE INPUT (SCHEME FINDER)
----------------------------------------- */
function startVoiceForSchemeFinder() {
    const rec = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
    rec.lang = "en-IN";
    rec.start();

    rec.onresult = e => {
        let text = e.results[0][0].transcript.toLowerCase();

        if (text.includes("age")) document.querySelector("input[name='age']").value = numberFromText(text);
        if (text.includes("income")) document.querySelector("input[name='income']").value = numberFromText(text);
        if (text.includes("student")) setValue("select[name='occupation']", "Student");
        if (text.includes("farmer")) setValue("select[name='occupation']", "Farmer");
        if (text.includes("tamil nadu")) setValue("select[name='state']", "Tamil Nadu");
        if (text.includes("kerala")) setValue("select[name='state']", "Kerala");
        if (text.includes("bihar")) setValue("select[name='state']", "Bihar");
        if (text.includes("delhi")) setValue("select[name='state']", "Delhi");

        if (text.includes("find")) document.querySelector("form").submit();
    };
}


/* -----------------------------------------
   VOICE INPUT (SKILL MATCHER)
----------------------------------------- */
function startVoiceForSkillMatcher() {
    const rec = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
    rec.lang = "en-IN";
    rec.start();

    rec.onresult = e => {
        let text = e.results[0][0].transcript.toLowerCase();

        if (text.includes("income")) document.querySelector("input[name='income']").value = numberFromText(text);
        if (text.includes("skills")) document.querySelector("input[name='skills']").value = text.replace("skills", "");
        if (text.includes("education")) updateEdu(text);
        if (text.includes("find")) document.querySelector("form").submit();
    };
}

function updateEdu(text) {
    if (text.includes("10")) setValue("select[name='education']", "10th");
    if (text.includes("12")) setValue("select[name='education']", "12th");
    if (text.includes("graduate")) setValue("select[name='education']", "Graduate");
}


/* -----------------------------------------
   GENERAL VOICE (HOME PAGE)
----------------------------------------- */
function homeVoice() {
    const rec = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
    rec.lang = "en-IN";
    rec.start();

    rec.onresult = e => {
        let text = e.results[0][0].transcript.toLowerCase();

        if (text.includes("scheme")) window.location.href = "/scheme_finder";
        if (text.includes("skill")) window.location.href = "/skill_matcher";
        if (text.includes("chat")) window.location.href = "/chatbot";
    };
}


/* -----------------------------------------
   HELPER TO EXTRACT NUMBERS
----------------------------------------- */
function numberFromText(text) {
    let num = text.match(/\d+/);
    return num ? num[0] : "";
}


/* -----------------------------------------
   SCHEME COMPARISON LOGIC
----------------------------------------- */
function addToCompare(name) {
    let list = JSON.parse(localStorage.getItem("compareList") || "[]");

    if (list.includes(name)) {
        alert("Already added!");
        return;
    }

    list.push(name);

    if (list.length > 2) {
        alert("You can compare only 2 schemes.");
        return;
    }

    localStorage.setItem("compareList", JSON.stringify(list));
    alert(name + " added for comparison");

    if (list.length === 2) {
        const query = encodeURIComponent(JSON.stringify(list));
        window.location.href = "/compare?list=" + query;
    }
}


/* -----------------------------------------
   CHATBOT AUTO SCROLL
----------------------------------------- */
window.addEventListener("load", () => {
    const chatBox = document.querySelector(".chat-box");
    if (chatBox) chatBox.scrollTop = chatBox.scrollHeight;
});
