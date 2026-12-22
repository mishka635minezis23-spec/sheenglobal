var $maskRule = $("#mask-rule"),
    $mask = $("#mask"),
	$mask3 = $("#mask3"),
    $winning = $(".winning"),
    $card = $("#card"),
    $close = $("#close");




$(".a2").click(function () {
    $mask3.show();
});


$("#close-rule").click(function () {
    $maskRule.hide();
});
$("#close-rule1").click(function () {
    $mask3.hide();
});



$("#close,.win,.btn").click(function () {
    //$close.click(function () {
        $mask.hide();
	    $("#mask2").hide();
        $winning.removeClass("reback");
        $card.removeClass("pull");
});






