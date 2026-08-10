package com.lecture.user.dto;

import com.lecture.user.entity.CompanyProfile;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import lombok.*;

import java.math.BigDecimal;

public class CompanyProfileDto {

    @Getter
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class UpdateRequest {
        private String industry;

        @Min(value = 1, message = "임직원 수는 1명 이상이어야 합니다")
        private Integer employeeCount;

        @Min(value = 15, message = "평균 연령은 15세 이상이어야 합니다")
        @Max(value = 100, message = "평균 연령은 100세 이하여야 합니다")
        private Double averageAge;

        private String location;

        @DecimalMin(value = "0.0", message = "1인당 예산은 0 이상이어야 합니다")
        private BigDecimal budgetPerEmployee;

        private String interestCategory;
    }

    @Getter
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class Response {
        private Long userId;
        private String industry;
        private Integer employeeCount;
        private Double averageAge;
        private String location;
        private BigDecimal budgetPerEmployee;
        private String interestCategory;

        public static Response empty(Long userId) {
            return Response.builder().userId(userId).build();
        }

        public static Response from(CompanyProfile profile) {
            return Response.builder()
                    .userId(profile.getUserId())
                    .industry(profile.getIndustry())
                    .employeeCount(profile.getEmployeeCount())
                    .averageAge(profile.getAverageAge())
                    .location(profile.getLocation())
                    .budgetPerEmployee(profile.getBudgetPerEmployee())
                    .interestCategory(profile.getInterestCategory())
                    .build();
        }
    }
}
