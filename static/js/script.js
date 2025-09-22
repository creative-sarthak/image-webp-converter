$(document).ready(function(){
    $('#slider').on('input', function(){
        $('#target_kb').val($(this).val());
    });
    $('#target_kb').on('input', function(){
        let val = $(this).val();
        if(val < 20) val = 20;
        if(val > 500) val = 500;
        $('#slider').val(val);
    });
});
