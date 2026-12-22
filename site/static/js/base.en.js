function TokenSubmit(target) {
	var form = $(target).attr('data-form');
	var data = $("#" + form).serialize();
	var url = $("#" + form).attr('action');
	$(target).attr('disabled',"disabled");
	mui.showLoading("loading...", "div");
	$.post(url, data, function (data) {
		mui.hideLoading();

		if (data.url) {
			mui.alert(data.msg, function () {
				window.location.href = data.url;
			})
		} else {
	
			$(target).attr('disabled',null);
			$("#token").val(data.data['token']);
			mui.alert(data.msg);
		}
		
	}, 'json')
}

function FormSubmit(target) {
	var form = $(target).attr('data-form');
	var data = $("#" + form).serialize();
	var url = $("#" + form).attr('action');
	$(target).attr('disabled',"disabled");
	mui.showLoading("loading...", "div");
	$.post(url, data, function (data) {
		mui.hideLoading();

		if (data.url) {
			mui.alert(data.msg, function () {
				window.location.href = data.url;
			})
		} else {
			
			$(target).attr('disabled',null);
			
			mui.alert(data.msg);
		}
		
	}, 'json')
}

function Form_Submit(target) {
    var form = $(target).attr('data-form');
    var data = $("#" + form).serialize();
    var url = $("#" + form).attr('action');
    mui.showLoading("loading...", "div");
    $.post(url, data, function (data) {
		mui.hideLoading();
		if (data.url) {
			mui.alert(data.msg,function(){
				document.write(data.url); 
			})

		} else {
			mui.alert(data.msg);
		}
        
    }, 'json')
}



function sendMessage(obj) {
			var obj = $(obj);
			var thisevent=obj.attr('data-event');
			var s = 120;
	
			var phone = $.trim($('input[name="mobile"]').val());
		
			
		
			//obj.removeAttr('onclick');

			callback();

			var T = window.setInterval(callback, 1000);

			function callback() {
		

				if (s <= 0) {

					window.clearInterval(T);
					obj.attr("disabled", false).val("Send"); 
					//obj.attr('onclick',"sendMessage(this);");
					obj.val('Send');
				} else {
					obj.val( --s + " S");
					return ;
				}
			}
			

			$.ajax({
				url:"/index/sms/send",
				type: 'post',
				dataType: 'json',
				data:{type:$(obj).attr('rel'),type:thisevent,mobile:phone, scene:3},
				success: function (res) {
					
					obj.attr("disabled", "disabled");
						
					
					mui.alert(res.msg);
					
				},error:function(e){
					mui.alert('system error');
				}
			})
}




function sendemail(obj) {
			var obj = $(obj);
			var thisevent=obj.attr('data-event');
			var s = 300;
			var email = $.trim($('input[name="email"]').val());
			console.log(email);
			if (!validateEmail(email)){
				 
				 mui.alert("Email format error");
				return false;
			}
			
			obj.attr("disabled", "disabled");
			//obj.removeAttr('onclick');

			callback();

			var T = window.setInterval(callback, 1000);

			function callback() {
				if (s <= 0) {

					window.clearInterval(T);
					obj.attr("disabled", false).val("Send"); 
					//obj.attr('onclick',"sendMessage(this);");
					obj.val('Send');
				} else {
					obj.val( --s + " S");
					return ;
				}
			}
			

			$.ajax({
				url:"/index/email/send",
				type: 'post',
				dataType: 'json',
				data:{type:$(obj).attr('rel'),type:thisevent,email:email, scene:3},
				success: function (res) {
					if (res.code == 1) {
						mui.alert('success');
					} else {
						mui.alert('fail');
					}
				}
			})
}


function validateEmail(email) {
  const pattern =/^([a-zA-Z]|[0-9])(\w|\-)+@[a-zA-Z0-9]+\.([a-zA-Z]{2,4})$/;
  return pattern.test(email);
}