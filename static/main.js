console.log('JS 連上了');

let resultData = null;

// 元素放最上面
const photoInput = document.querySelector("#photo");
const previewList = document.querySelector(".preview-list");
const fileCount = document.querySelector("#file_count");

const itemList = document.querySelector(".item-list");
const labelMap = { fresh: "新鮮", semi_fresh: "快爛", rotten: "爛掉" };
const classMap = { fresh: "fresh", semi_fresh: "semi_fresh", rotten: "rotten" };

const btn = document.querySelector("#start_btn");
const typeSelect = document.querySelector("#type");
const result = document.querySelector("#result");

const chineseRecipe = document.querySelector("#chinese_recipe");
const westernRecipe = document.querySelector("#western_recipe");
const chineseList = document.querySelector("#chinese_recipe .recipe-list");
const westernList = document.querySelector("#western_recipe .recipe-list");

const noChinese = document.querySelector("#no_chinese");
const noWestern = document.querySelector("#no_western");
const noRecipe = document.querySelector("#no_recipe");

const toWesternBtn = document.querySelector("#no_chinese button");
const toChineseBtn = document.querySelector("#no_western button");

// "chinese" / "western" 拿到對應的元素
const sections = { chinese: chineseRecipe, western: westernRecipe };
const hints = { chinese: noChinese, western: noWestern };

photoInput.addEventListener("change", function(){
    const files = photoInput.files; //放在事件函式裡面，這樣選擇的時候才會存進去，不然本來放外面使用者根本還沒選
    previewList.innerHTML = ""; //先清空

    // 顯示選了幾張
    fileCount.textContent = files.length === 0 ? "未選取照片" : `已選 ${files.length} 張`;

    for (let i = 0; i < files.length; i++){
        console.log(files[i].name);
        const url = URL.createObjectURL(files[i]);
        const img = document.createElement("img");
        img.src = url;
        previewList.appendChild(img);
    }
    //每次重新刷新一張img（不是同一張），因為每次的img都是新元素
});

function renderItems(items) {
  itemList.innerHTML = "";

  for (const item of items) {
    const card = document.createElement("div");
    card.classList.add("item-card");

    if (item.freshness === null) {
      card.classList.add("unknown"); //對應null在css的class
      card.textContent = item.name + "（不判斷）";
    } else {
      card.classList.add(classMap[item.freshness]);
      card.textContent = (`${item.name} ${labelMap[item.freshness]}`);
    }

    itemList.appendChild(card);
  }
}

function renderDiscardHint(items) {
  // 先移除上一次分析留下的提示
  const oldHint = document.querySelector("#discard_hint");
  if (oldHint) {
    oldHint.remove();
  }

  // 收集爛掉的食材名稱，同名只留一個
  const names = [];
  for (const item of items) {
    if (item.freshness === "rotten" && !names.includes(item.name)) {
      names.push(item.name);
    }
  }

  // 沒有爛掉的食材，就不顯示提示
  if (names.length === 0) {
    return;
  }

  const hint = document.createElement("p");
  hint.id = "discard_hint";
  hint.textContent = `請丟棄：${names.join("、")}（已爛掉，不列入食譜推薦）`;
  itemList.after(hint);
}

function renderRecipes(list, container) {
  container.innerHTML = ""; //清空的是recipe-list，所以h2不會被清掉

  for (const r of list) {
    const card = document.createElement("div");
    card.classList.add("recipe-card");  //not recipe-list!!!要建置的是recipe-card

    const title = document.createElement("h3");
    title.textContent = r.name;
    card.appendChild(title);

    const rate = document.createElement("p");
    rate.textContent = `配對率 ${Math.round(r.match * 100)}%`;
    card.appendChild(rate);

    const ul = document.createElement("ul");

    for (const food of r.have) {
      const li = document.createElement("li");
      li.textContent = food;
      ul.appendChild(li);
    }

    for (const food of r.missing) {
      const li = document.createElement("li");
      li.textContent = food;
      li.classList.add("missing");
      ul.appendChild(li);
    }

    card.appendChild(ul);
    container.appendChild(card);
  }
}

function hideAllRecipes() {
  chineseRecipe.hidden = true;
  westernRecipe.hidden = true;
  noChinese.hidden = true;
  noWestern.hidden = true;
  noRecipe.hidden = true;
}

function showRecipes(type) {
  hideAllRecipes();

  let other;
  if (type === "chinese") {
    other = "western";
  } else {
    other = "chinese";
  }

  if (resultData.recipes[type].length > 0) {
    sections[type].hidden = false;          // 選的有食譜
  } else if (resultData.recipes[other].length > 0) {
    hints[type].hidden = false;             // 選的沒有，另一種有
  } else {
    noRecipe.hidden = false;                // 兩種都沒有
  }
}

btn.addEventListener("click", async function () {
  // 每次都會更動，所以不能放外面
  const files = photoInput.files;
  const type = typeSelect.value;

  if (files.length === 0) {
    alert("請先選擇照片");
    return; //沒有選照片就不往下跑了，直接結束函式
  }

  const formData = new FormData(); // 建空箱子裝檔案和文字
  for (const file of files) {
    formData.append("photos", file); // 對應Flask的getlist("photos")
  }
  formData.append("type", type); // form.get("type")

  btn.disabled = true;  // 在分析的時候不能重複按
  btn.textContent = "分析中⋯";

  try {
    const res = await fetch("/api/analyze", { // 送去分析，把結果存在res
      method: "POST",
      body: formData, //要送去的東西
    });

    if (!res.ok) {
      throw new Error("伺服器錯誤 " + res.status);
    }

    resultData = await res.json(); // JSON to js

    renderItems(resultData.items); // 產生recipe-card
    renderDiscardHint(resultData.items); 
    result.hidden = false;

    // 都先產生好，顯示要的，這樣要換就更改hidden就好
    renderRecipes(resultData.recipes.chinese, chineseList);
    renderRecipes(resultData.recipes.western, westernList);
    showRecipes(type);

  } catch (err) {
    console.log(err);
    alert("分析失敗，請再試一次");
  } finally {
    btn.disabled = false; // 成功或失敗都要恢復按鈕
    btn.textContent = "開始分析";
  }
});

toWesternBtn.addEventListener("click", function () {
  westernRecipe.hidden = false;
  noChinese.hidden = true;
});

toChineseBtn.addEventListener("click", function () {
  chineseRecipe.hidden = false;
  noWestern.hidden = true;
});