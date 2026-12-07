console.log('JS 連上了');

const someImg = 0;

const preview = document.querySelector('#preview');
preview.addEventListener('change', function(){
    someImg.hidden = false;
    const file = photoInput.files[0];
    const url = URL.createObjectURL(file);
    someImg.src = url;
});

const photoInput = document.querySelector('#photo');
photo.addEventListener('change', function(){
    console.log(photoInput.files[0].name);
});

const btn = document.querySelector('#start_btn');
const type = document.querySelector('#type');
btn.addEventListener('click', function(){
    if(photoInput.files.length === 0){
        alert('請先選擇照片');
    }
    else{
        console.log(photoInput.files[0].name);
        console.log(type);
    }
});