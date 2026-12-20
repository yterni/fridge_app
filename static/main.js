console.log('JS 連上了');
const fakeData = {
  items: [
    { name: "tomato", freshness: "semi_fresh" },
    { name: "milk", freshness: null },
    { name: "beef", freshness: null },
    { name: "spinach", freshness: "fresh" },
    { name: "banana", freshness: "rotten" }
  ],
  recipes: {
    chinese: [
      { name: "番茄炒蛋", score: 3, match: 0.67, have: ["tomato", "egg"], missing: ["scallion"] },
      { name: "炒菠菜", score: 1, match: 0.5, have: ["spinach"], missing: ["garlic"] }
    ],
    western: [
      { name: "Tomato Omelette", score: 3, match: 0.75, have: ["tomato", "egg"], missing: ["butter"] }
    ]
  }
};

// 元素放最上面
const photoInput = document.querySelector("#photo");
const previewList = document.querySelector(".preview-list");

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

  if (fakeData.recipes[type].length > 0) {
    sections[type].hidden = false;          // 選的有食譜
  } else if (fakeData.recipes[other].length > 0) {
    hints[type].hidden = false;             // 選的沒有，另一種有
  } else {
    noRecipe.hidden = false;                // 兩種都沒有
  }
}

btn.addEventListener("click", function(){
    if(photoInput.files.length === 0){
        alert('請先選擇照片');
    }
    else{
        console.log(photoInput.files[0].name);
        console.log(typeSelect.value); //寫type會印出整個<select>，要記得寫.value
        renderItems(fakeData.items);
        result.hidden = false;

        // 都先產生好，顯示要的，這樣要換就更改hidden就好
        renderRecipes(fakeData.recipes.chinese, chineseList);
        renderRecipes(fakeData.recipes.western, westernList);
        showRecipes(typeSelect.value);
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