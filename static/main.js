console.log('JS 連上了');
const fakeData = {
  items: [
    { name: "tomato", freshness: "semi_fresh" },
    { name: "milk", freshness: null },
    { name: "beef", freshness: null },
    { name: "spanich", freshness: "fresh" },
    { name: "banana", freshness: "rotten" }
  ]
};

const photoInput = document.querySelector('#photo');
const previewList = document.querySelector(".preview-list");
// const preview = document.querySelector('.preview');
// photoInput.addEventListener('change', function(){
//     const files = photoInput.files; //放在事件函式裡面，這樣選擇的時候才會存進去，不然本來放外面使用者根本還沒選
//     for (let i = 0; i < files.length; i++){
//         console.log(files[i].name);
//         const url = URL.createObjectURL(files[i]); //檔案轉網址
//         preview.src = url; //交給img顯示
//         preview.hidden = false;
//     }
// });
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
});

const btn = document.querySelector('#start_btn');
const typeSelect = document.querySelector('#type');
btn.addEventListener('click', function(){
    if(photoInput.files.length === 0){
        alert('請先選擇照片');
    }
    else{
        console.log(photoInput.files[0].name);
        console.log(typeSelect.value); //寫type會印出整個<select>，要記得寫.value
    }
});

const itemList = document.querySelector(".item-list");
const classMap = { fresh: "新鮮", semi_fresh: "快爛", rotten: "爛掉" };
function renderItems(items) {
  itemList.innerHTML = "";

  for (const item of items) {
    const card = document.createElement("div");
    card.classList.add("item-card");

    if (item.freshness === null) {
      card.classList.add("unknwon");     // 對應你的 CSS class
      card.textContent = item.name + "（不判斷）";
    } else {
      card.classList.add(classMap[item.freshness]);
      card.textContent = `${item.name} ${classMap[item.freshness]}`;   // 例如 "tomato 快爛"
    }

    itemList.appendChild(card);
  }
}