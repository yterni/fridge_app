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

const photoInput = document.querySelector('#photo');
const previewList = document.querySelector(".preview-list");
photoInput.addEventListener('change', function(){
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


const itemList = document.querySelector(".item-list");
const labelMap = { fresh: "新鮮", semi_fresh: "快爛", rotten: "爛掉" };
const classMap = { fresh: "fresh", semi_fresh: "semi_fresh", rotten: "rotten" };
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


const recipeList = document.querySelector(".recipe-list");
const chinseRecipe = document.querySelector('#chinese_recipe');
const westernRecipe = document.querySelector('#western_recipe');
function renderRecipes(list, container){

    if(container === "Srambled eggs"){
      chinseRecipe.innerHTML="";
      const type = document.createElement("h2");
      type.textContent = "中式食譜";
      chinseRecipe.appendChild(type);
      chinseRecipe.hidden = false;
      document.body.appendChild(chinseRecipe)
    }

    if(container === "Omelette"){
      westernRecipe.innerHTML="";
      const type = document.createElement("h2");
      type.textContent = "西式食譜";
      westernRecipe.appendChild(type);
      westernRecipe.hidden = false;
      document.body.appendChild(westernRecipe)
    }

    recipeList.innerHTML="";

    const recipeCard = document.createElement("div");

    const title = document.createElement("h3");
    title.textContent = (container);
    recipeCard.appendChild(title);

    const matchRate = document.createElement("p");
    const rate = 0.6;
    matchRate.textContent = (`配對率 ${Math.round(rate * 100)}%`);

    const foodList = document.createElement("ul");
    for (const item of list){
      const li = document.createElement("li");
      if(item.missing === true){
        li.classList.add("missing");
      }
      li.textContent = item.name;
      foodList.appendChild(li);
    }
    recipeCard.appendChild(foodList);

    document.body.appendChild(recipeCard);
}

const btn = document.querySelector('#start_btn');
const typeSelect = document.querySelector('#type');
const result = document.querySelector('#result');
btn.addEventListener('click', function(){
    if(photoInput.files.length === 0){
        alert('請先選擇照片');
    }
    else{
        console.log(photoInput.files[0].name);
        console.log(typeSelect.value); //寫type會印出整個<select>，要記得寫.value
        renderItems(fakeData.items);
        result.hidden = false;

        if(typeSelect === "chinese"){
          renderRecipes(fakeData.items, fakeRecipes.chinese);
        }else if(typeSelect === "western"){
          renderRecipes(fakeData.items, fakeRecipes.western);
        }
    }
});