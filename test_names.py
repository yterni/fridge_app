from detect import model

for i, name in model.names.items():   # .items() 會同時拿到編號和名稱
    print(i, name)