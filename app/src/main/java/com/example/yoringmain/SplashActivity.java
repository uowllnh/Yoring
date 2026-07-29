package com.example.yoringmain;

import androidx.activity.EdgeToEdge;
import androidx.appcompat.app.AppCompatActivity;

import android.content.Intent;
import androidx.core.content.ContextCompat;
import android.os.Bundle;
import android.os.Handler;
import android.widget.ImageView;

import com.bumptech.glide.Glide;

public class SplashActivity extends AppCompatActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_splash);

        EdgeToEdge.enable(this);


        ImageView gif_logo = (ImageView) findViewById(R.id.gif_logo);
        Glide.with(this).load(R.drawable.ani_logo).into(gif_logo);

        gif_logo.bringToFront();

        new Handler().postDelayed(new Runnable() {
            @Override
            public void run() {
                Intent intent = new Intent(SplashActivity.this, MainPage.class);
                startActivity(intent);
                finish();
            }
        },3000);
    }
}