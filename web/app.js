const form = document.querySelector("form");
const report = document.querySelector("#report");
const error = document.querySelector("[role=alert]");
const submit = document.querySelector("#submit");

function clearReport() {
  report.replaceChildren();
  error.textContent = "";
}

form.addEventListener("input", clearReport);
for (const input of form.querySelectorAll("input[type=file]")) {
  const field = input.closest("section").querySelector("textarea");
  const summary = document.createElement("p");
  input.parentElement.before(summary);
  input.addEventListener("change", () => {
    const file = input.files[0];
    summary.replaceChildren();
    field.disabled = Boolean(file);
    field.style.display = file ? "none" : "";
    if (!file) return;
    summary.textContent = file.name + " ";
    const remove = document.createElement("button");
    remove.type = "button";
    remove.textContent = "移除";
    remove.onclick = () => {
      input.value = "";
      input.dispatchEvent(new Event("change"));
      clearReport();
    };
    summary.append(remove);
  });
}

document.querySelector("#sample").onclick = () => {
  form.reset();
  for (const input of form.querySelectorAll("input")) {
    input.dispatchEvent(new Event("change"));
  }
  form.elements.job.value = "AI 全栈开发实习生\n能用 FastAPI 开发接口。\n熟悉 React 页面开发。\n掌握 Docker 部署。";
  form.elements.resume.value = "项目后端使用 FastAPI，我负责 React 前端页面开发。";
  clearReport();
};

function add(parent, tag, content) {
  const node = document.createElement(tag);
  node.textContent = content;
  parent.append(node);
  return node;
}

form.onsubmit = async event => {
  event.preventDefault();
  clearReport();
  const data = new FormData(form);
  submit.disabled = true;
  submit.textContent = "分析中…";
  try {
    const response = await fetch("/api/review", { method: "POST", body: data });
    const rows = await response.json();
    if (!response.ok) throw new Error(rows.detail);
    if (!rows.length) {
      throw new Error("未识别到支持的技术关键词，请试试 FastAPI、React 或 Docker。");
    }
    add(report, "h2", "分析结果 · " + rows.length + " 项技能");
    for (const row of rows) {
      const card = add(report, "article", "");
      const title = add(card, "h3", row.skill);
      const badge = add(title, "span", row.status);
      if (row.status === "有相关项目经历") badge.className = "match";
      add(card, "p", "岗位要求　" + row.requirement);
      add(card, "p", "简历原文　" + (row.evidence || "未找到相关描述"));
      add(card, "p", "下一步　" + row.advice);
    }
    report.scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (err) {
    error.textContent = err.message;
  } finally {
    submit.disabled = false;
    submit.textContent = "开始分析 →";
  }
};
